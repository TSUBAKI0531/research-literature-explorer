from datetime import date
import csv, io, re, json
from typing import Dict, Set

def require(ok, field):
    if not ok:
        raise ValueError(field)

class DuplicateKey(ValueError):
    pass


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            # Only disclose known schema names, never arbitrary input strings.
            fields = "month papers title journal publication_date source ids themes added references day file row in_original".split()
            raise DuplicateKey("JSON キー重複: " + (key if key in fields else "未知の項目"))
        result[key] = value
    return result


def parse_index(raw):
    require(len(raw)<=20*1024**2, '20 MiB 超過')
    try:
        data=json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique_object)
    except DuplicateKey:
        raise
    except (ValueError, RecursionError):
        raise ValueError('JSON / UTF-8') from None
    require(isinstance(data,dict),'root')
    m=data.get('month')
    require(isinstance(m,str) and re.fullmatch('[0-9]{4}-[0-9]{2}',m),'month')
    try:
        date.fromisoformat(m+'-01')
    except ValueError:
        raise ValueError('month') from None
    require(isinstance(data.get('papers'),list),'papers')
    seen, refs=set(),set()
    for i,p in enumerate(data['papers']):
        pos=f'papers[{i}]'
        require(isinstance(p,dict),pos)
        for k in ('title','journal','source','publication_date'):
            require(isinstance(p.get(k),str) and p[k].strip(),pos+'.'+k)
        for k in ('ids','themes'):
            require(isinstance(p.get(k),list) and all(isinstance(t,str) for t in p[k]),pos+'.'+k)
        require(type(p.get('added')) is bool,pos+'.added')
        ids=[t[5:] for t in p['ids'] if t.startswith('pmid:')]
        require(len(ids)==1 and re.fullmatch('[1-9][0-9]*',ids[0]) and ids[0] not in seen,pos+'.ids PMID欠損・形式（先頭0不可）・重複')
        for k, ident in enumerate(p['ids']):
            if ident.startswith('doi:'):
                value = ident[4:]
                require(value and not re.search(r'[|\s]', value), f'{pos}.ids[{k}] DOI空欄・空白・区切り文字')
        p['pmid']=ids[0]
        seen.add(ids[0])
        themes=set()
        require(isinstance(p.get('references'),list) and p['references'],pos+'.references')
        for j,r in enumerate(p['references']):
            loc=pos+f'.references[{j}]'
            require(isinstance(r,dict),loc)
            day=r.get('day')
            try:
                require(date.fromisoformat(day).isoformat()==day and day[:7]==m,loc)
            except (ValueError,TypeError):
                raise ValueError(loc+'.day 対象月内の実在日を指定') from None
            f=r.get('file')
            match=isinstance(f,str) and re.fullmatch(r'daily/([a-z0-9_]+)/'+m+r'/daily_\1_papers_'+day.replace('-','')+r'\.json',f)
            require(match,loc+'.file パス不一致')
            themes.add(match[1])
            row=r.get('row')
            require(type(row) is int and row>0 and (f,row) not in refs,loc+'.row 番号・重複')
            refs.add((f,row))
            require(type(r.get('in_original')) is bool,loc+'.in_original')
        require(themes==set(p['themes']),pos+'.themes 不一致')
        require(not any(re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\ud800-\udfff]',s) for s in [p['title'],p['journal'],p['source'],p['publication_date'],*p['ids']]),pos+' 文字コード')
    return data

def matching(p,f):
    for r in p['references']:
        if f.get('theme') and f['theme']!=r['file'].split('/')[1]: continue
        if f.get('start_date') and r['day']<f['start_date']: continue
        if f.get('end_date') and r['day']>f['end_date']: continue
        yield r

def first(p):
    return min(r['day'] for r in p['references'])

def filter_papers(data,filters):
    q=filters.get('q','').casefold().strip()
    def include(p):
        return (any(q in t.casefold() for t in [p['title'],p['journal'],*p['ids']])
                and (not filters.get('journal') or filters['journal']==p['journal'])
                and (not filters.get('cross_only') or len(set(p['themes']))>=2)
                and any(matching(p,filters)))
    return sorted(filter(include,data['papers']),key=lambda p:(first(p),p['pmid']))

def group_by_day(data,filters):
    groups={}
    for p in filter_papers(data,filters):
        for day in {r['day'] for r in matching(p,filters)}:
            groups.setdefault(day,[]).append(p)
    return dict(sorted(groups.items()))

def export_csv(data: Dict, selected_pmids: Set[str]) -> bytes:
    if not selected_pmids:
        return b""
    
    output = io.StringIO()
    writer = csv.writer(output, quoting=csv.QUOTE_ALL, lineterminator='\r\n')
    writer.writerow(["month","pmid","doi","title","journal","publication_date","source","added","themes","theme","day","file","row","in_original"])

    # Collect all relevant references for selected PMIDs
    rows = []
    for p in data["papers"]:
        pmid = next((id_str[5:] for id_str in p["ids"] if id_str.startswith("pmid:")), None)
        if pmid in selected_pmids:
            doi = "|".join(sorted({t[4:] for t in p["ids"] if t.startswith("doi:")}))
            themes_str = "|".join(sorted(set(p["themes"])))
            added_str = "true" if p["added"] else "false"
            
            for ref in p["references"]:
                # Determine theme from file path: daily/{theme}/...
                theme_from_file = ref["file"].split('/')[1]
                
                row = [
                    data["month"],
                    pmid,
                    doi,
                    p["title"],
                    p["journal"],
                    p["publication_date"],
                    p["source"],
                    added_str,
                    themes_str,
                    theme_from_file,
                    ref["day"],
                    ref["file"],
                    ref["row"],
                    "true" if ref["in_original"] else "false"
                ]
                # Excel/CSV protection
                for i in range(len(row)):
                    val = str(row[i])
                    if val.startswith(('\t', '\r', '\n')) or val.lstrip(' \t\r\n\u3000\ufeff\u200b').lstrip().startswith(('=', '+', '-', '@', '＝', '＋', '－', '＠')):
                        row[i] = "'" + val
                rows.append(row)

    # Sort: pmid, day, file, row
    # Since we need to sort by pmid (which is in the row), we use the row content
    rows.sort(key=lambda x: (x[1], x[10], x[11], int(x[12])))
    
    for r in rows:
        writer.writerow(r)
        
    return output.getvalue().encode("utf-8-sig")