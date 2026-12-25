"""Single-GPU Maxwell inference. Reuse the frozen planner, gate and parser."""
from pathlib import Path
import json,sys,os,time,hashlib
import plan as run
from plan import spec

def batches(stream,pair,queue,r,size):
    keys=sorted(queue,key=lambda k:len(queue[k]))
    for start in range(0,len(keys),size):
        seed=int(run.digest(f'231226/{stream}/{pair}/{r}/{start}')[:8],16)
        yield start,keys[start:start+size],seed

def main(stage,pair,mode):
    if stage not in ('mt','read') or pair not in ('7','32') or mode not in ('smoke','study'):
        raise ValueError('Bad stage, pair or mode')
    import torch,transformers,bitsandbytes,accelerate
    from transformers import AutoModelForCausalLM,AutoTokenizer,AutoProcessor,Gemma3ForConditionalGeneration,BitsAndBytesConfig
    job=os.environ['SLURM_JOB_ID']
    mt=stage=='mt'
    small=mt and pair=='7'
    size=4 if small or (not mt and pair=='7') else 6
    if torch.cuda.device_count()!=1:raise RuntimeError('One Slurm-visible GPU required')
    gpu=torch.cuda.get_device_properties(0)
    print(gpu,flush=True)
    if gpu.major<7 or gpu.total_memory < (10 if small else 30)*1024**3:
        raise RuntimeError('Incompatible GPU allocation')
    name,rev=spec(stage,pair)
    out=Path(os.environ['BASE'])/'nf4-v1'/'runs'/pair
    out.mkdir(exist_ok=True,parents=True)
    common=dict(revision=rev,local_files_only=True,trust_remote_code=False)
    proc=(AutoTokenizer if mt else AutoProcessor).from_pretrained(name,**common)
    tok=proc if mt else proc.tokenizer
    tok.padding_side='left'
    if tok.pad_token_id is None:tok.pad_token=tok.eos_token
    # Qwen produced nonfinite sampling probabilities in the FP16 smoke test.
    dtype=torch.float32
    quant=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_use_double_quant=True,
       bnb_4bit_quant_type='nf4',bnb_4bit_compute_dtype=dtype)
    print(time.ctime(),name,rev,'loading',flush=True)
    cls=AutoModelForCausalLM if mt else Gemma3ForConditionalGeneration
    model=cls.from_pretrained(name,**common,dtype=dtype,quantization_config=quant,
                             attn_implementation='eager',device_map={'':0}).eval()
    if not getattr(model,'is_loaded_in_4bit',False) or any(p.device.type!='cuda' for p in model.parameters()):
        raise RuntimeError('Expected an NF4 model entirely on GPU')
    sample=dict(do_sample=True,temperature=0.7,top_p=0.9,top_k=0,num_beams=1,max_new_tokens=512,pad_token_id=tok.pad_token_id)
    config=dict(model=name,revision=rev,torch=str(torch.__version__),transformers=transformers.__version__,
          bitsandbytes=bitsandbytes.__version__,accelerate=accelerate.__version__,gpu=gpu.name,devices=1,
          dtype=str(dtype),weights='NF4 double quantization',compute='float32',attention='eager',
          batch_size=size,sample=sample,plan=run.plan_hash,
          runner=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    print(json.dumps(config),flush=True)
    def decode(queue,ids,seed,r,smoke=False):
        torch.manual_seed(seed)
        rendered=[]
        for k in ids:
            c=queue[k] if mt else [{'type':'text','text':queue[k]}]
            rendered.append(proc.apply_chat_template([dict(role='user',content=c)],tokenize=False,add_generation_prompt=True))
        inputs=tok(rendered,padding=True,return_tensors='pt',add_special_tokens=False).to('cuda:0')
        width=inputs.input_ids.shape[-1]
        with torch.inference_mode():
            sequences=model.generate(input_ids=inputs.input_ids,attention_mask=inputs.attention_mask,
                **sample)[:,width:].cpu().tolist()
        if len(sequences)!=len(ids):raise RuntimeError('Incomplete batch')
        part=[]
        for pos,(k,tokens) in enumerate(zip(ids,sequences)):
            raw=tok.decode(tokens,skip_special_tokens=True,clean_up_tokenization_spaces=False).strip()
            eos=model.generation_config.eos_token_id
            eos=eos if isinstance(eos,list) else [eos]
            stop=next((i for i,t in enumerate(tokens) if t in eos),len(tokens))
            cap=stop==sample['max_new_tokens']
            x=dict(id=k,hash=run.digest(queue[k]),attempt=r,seed=seed,position=pos,job=job,raw=raw,at_cap=cap,tokens=stop)
            if mt:
                # Synthetic prompts have no document-specific cue list.
                x.update(run.check('synthetic','limit',raw,cap) if smoke else run.gate(k,raw,cap))
            else:x['parsed']=None if cap else run.parse(raw)
            part.append(x)
        print(time.ctime(),'smoke' if smoke else 'batch',r,ids[0],len(part),'width',width,
              'peakGiB',round(torch.cuda.max_memory_allocated()/2**30,2),flush=True)
        return part
    # Synthetic inputs only. No study prompt or label is used to decide whether to start.
    fake=('Summarize this in English in one sentence. 博物館每日早上九時開放。' if mt else
          run.reader.format(context='A visitor arrives at noon.',goal='Plan museum entry.',
          question='Is the museum open at noon?',translation='The museum opens daily from 9 am until 4 pm.'))
    smoke={f'check{i}':fake for i in range(size)}
    result=decode(smoke,list(smoke),12345,0,True)
    if not any((x['ok'] if mt else x['parsed'] is not None) for x in result):
        raise RuntimeError('No valid output on synthetic smoke test')
    print('Technical smoke passed',flush=True)
    if mode=='smoke':return
    cfg=out/(stage+'_config.json')
    if cfg.exists() and json.loads(cfg.read_text())!=config:
        raise RuntimeError('Different run configuration. Use separate output directory.')
    run.save(cfg,config)
    def generate(stream,queue,r):
        rows=[]
        for start,ids,seed in batches(stream,pair,queue,r,size):
            path=out/f'{stream}_{r}_{start:03d}.json'
            if path.exists():
                part=json.loads(path.read_text())
                if [x['id'] for x in part]!=ids or any(x['hash']!=run.digest(queue[x['id']]) or
                    x['seed']!=seed or x['attempt']!=r for x in part):raise RuntimeError('Stale batch')
            else:
                part=decode(queue,ids,seed,r)
                run.save(path,part)
            rows+=part
        return rows
    if mt:
        todo=run.mtqueue()
        ok={}
        for r in range(8):
            if not todo:break
            for x in generate('mt',{k:run.prompt(k,r) for k in todo},r):
                if run.inspect_attempt(x):ok[x['id']]=x['raw']
            todo=[k for k in todo if k not in ok]
        j=dict(ok=ok,failed=todo)
        run.verify_delivery(j)
        run.save(out/'delivery.json',j)
        print(len(ok),'delivered',len(todo),'failed')
    else:
        j=json.loads((out/'delivery.json').read_text())
        run.verify_delivery(j)
        saved={}
        for f in sorted(out.glob('mt_[0-9]_*.json')):
            for x in json.loads(f.read_text()):
                k=x['id']
                if x['hash']!=run.digest(run.prompt(k,x['attempt'])):raise ValueError('Translation prompt mismatch')
                if run.inspect_attempt(x):
                    if k in saved:raise ValueError('Duplicate delivery')
                    saved[k]=x['raw']
        if saved!=j['ok']:raise ValueError('Unverified delivery')
        controls=generate('empty',run.emptyqueue(),0)
        assert len(controls)==200
        rows=generate('read',run.readqueue(j['ok']),0)
        assert len(rows)+2*len(j['failed'])==3000
        print('controls',len(controls),'read',len(rows),'invalid',sum(x['parsed'] is None for x in rows))
    run.save(out/(stage+'_done.json'),dict(job=job,config=config))
if __name__=='__main__':main(*sys.argv[1:])
