"""Recreate small aggregate audit artifacts from verified original bytes."""
import argparse
import csv
import json
from pathlib import Path
import pandas as pd
from .data import FEATURES, TARGET, XLS_SHA256, load, audit
from .split import partition


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',default='data/raw/uci_credit_default.xls')
    args = parser.parse_args()
    frame = load(args.data)
    result = audit(frame)
    root = Path('docs'); root.mkdir(exist_ok=True)
    (root/'data_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    pd.DataFrame(result['numeric_summary']).to_csv(root/'numeric_audit.csv',index=False)
    scalar = {k:v for k,v in result.items() if not isinstance(v,(dict,list))}
    scalar.update({f'class_{k}_count':v for k,v in result['class_counts'].items()})
    pd.DataFrame([{'characteristic':k,'value':v,'status':'measured-original-raw'} for k,v in scalar.items()]).to_csv(root/'table3_dataset_characteristics.csv',index=False)
    rows = []
    for i,name in enumerate(['ID',*FEATURES,TARGET]):
        code = 'ID' if i==0 else 'Y' if name==TARGET else f'X{i}'
        role = 'row_id' if i==0 else 'target' if name==TARGET else 'predictor'
        units, meaning, codes = '',name,''
        if name=='ID': meaning='Original customer identifier; never a predictor'
        elif name==TARGET: meaning='Next-month default'; codes='0 non-default; 1 default'
        elif name=='LIMIT_BAL': units='NTD'; meaning='Granted credit including supplementary family credit'
        elif name=='SEX': codes='1 male; 2 female'
        elif name=='EDUCATION': codes='1 graduate school; 2 university; 3 high school; 4 others; observed 0/5/6 undocumented'
        elif name=='MARRIAGE': codes='1 married; 2 single; 3 others; observed 0 undocumented'
        elif name=='AGE': units='years'; meaning='Age'
        elif name.startswith('PAY_') and not name.startswith('PAY_AMT'):
            month = {'PAY_0':'September','PAY_2':'August','PAY_3':'July','PAY_4':'June','PAY_5':'May','PAY_6':'April'}[name]
            meaning=f'Repayment status {month} 2005'; codes='-1 duly paid; 1..8 months delay; 9 at least nine; observed -2/0 undocumented'
        elif name.startswith('BILL_AMT') or name.startswith('PAY_AMT'):
            month = ['September','August','July','June','May','April'][int(name[-1])-1]
            meaning=('Bill statement' if name.startswith('BILL') else 'Previous payment')+f' {month} 2005'; units='NTD'
        rows.append(dict(uci_code=code,column=name,role=role,dtype='integer',units=units,meaning=meaning,codes=codes,
            source='UCI dataset 350 variable information',proposed_handling='exclude' if role=='row_id' else 'retain unchanged in raw'))
    pd.DataFrame(rows).to_csv(root/'data_dictionary.csv',index=False)
    roles = partition(frame,271828)
    hashes = {k:set(pd.util.hash_pandas_object(v[FEATURES],index=False)) for k,v in roles.items()}
    overlaps = [{ 'role_a':a,'role_b':b,'shared_exact_predictor_profiles':len(hashes[a]&hashes[b])}
        for i,a in enumerate(hashes) for b in list(hashes)[i+1:]]
    pd.DataFrame(overlaps).to_csv(root/'profile_overlap_audit.csv',index=False)
    print(json.dumps({k:v for k,v in result.items() if k!='numeric_summary'},indent=2))


if __name__=='__main__':
    main()
