"""Write a chosen parameter set, run period and print settings into a SWAT+ Toolbox .spt project
(text edit that keeps CRLF line endings). Close SWAT+ Toolbox before running.
Usage: python set_toolbox_final_parameters.py <in.spt> <out.spt>"""
import sys,re,yaml
src,dst=sys.argv[1],sys.argv[2]
L=open(src,newline='').read().split('\r\n')
vals=dict(cn2=-6.36,esco=0.63,awc=-0.02,perco=0.87,alpha=0.17,flo_min=2.4,revap_co=0.12,chk=4.55,deep_seep=0.23,surlag=0.52,bf_max=1.39)
s=L.index('    scenario_name: Calibration')
e=next(i for i in range(s,len(L)) if L[i]=='savedParameters:')
cur=None; sec=None; done=set()
for i in range(s,e):
    l=L[i]
    if l.startswith('      run_date_end: '): L[i]='      run_date_end: 2021-03-31T00:00:00.0000000'; done.add('end')
    elif l.startswith('      run_warmup: '): L[i]='      run_warmup: 2'; done.add('warm')
    m=re.match(r'^    - name: (\S+)$',l)
    if m: cur=m.group(1)
    if cur in vals and l.startswith('      value: '): L[i]=f'      value: {vals[cur]}'; done.add(cur); cur=None
    m=re.match(r'^      (\w+):$',l)
    if m: sec=m.group(1)
    want={'channel':('daily',),'aquifer':('daily',),'wb_basin':('daily','monthly'),'wb_lsu':('daily',),'wb_hru':('monthly',)}
    m=re.match(r'^        (subdaily|daily|monthly|yearly|annual_average): (true|false)$',l)
    if m and sec in ('channel','reservoir','aquifer','nut_basin','nut_lsu','nut_hru','wb_basin','wb_lsu','wb_hru','plt_basin','plt_lsu','plt_hru'):
        v='true' if m.group(1) in want.get(sec,()) else 'false'; L[i]=f'        {m.group(1)}: {v}'; done.add('p_'+sec)
open(dst,'w',newline='').write('\r\n'.join(L))
print(sorted(done))
d=yaml.safe_load(open(dst)); c=d['scenario']['Calibration']
print(c['run_options']['run_date_end'],c['run_options']['run_warmup'],[(p['name'],p['value']) for p in c['current_parameters']])
print({k:[t for t,v in x.items() if v] for k,x in c['print_settings'].items()})
