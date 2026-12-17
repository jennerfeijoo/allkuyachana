"""Build the English and Danish static sites, including the search and quiz data."""
from pathlib import Path
import json
import re
from bs4 import BeautifulSoup
from recursos import GRUPOS, NOTAS

LOCALES=Path('_src/locales')
def load(name):
    return json.loads((LOCALES/name).read_text(encoding='utf-8'))

def write_js(path,name,rows):
    payload=json.dumps(rows,ensure_ascii=False)
    path.write_text(f'const {name} = {payload};\n',encoding='utf-8')

def clean(text):
    return ' '.join(text.split())

def flatten(soup):
    # Translate whole sentences instead of splitting phrases at inline emphasis.
    for el in soup.select('p,li,blockquote,td,th,summary,figcaption,.note:not(:has(h3))'):
        if not el.find(['p','h2','li','ul','ol','details','a','svg','cite','div']) and not el.has_attr('class'):
            el.string=el.get_text()

class Locale:
    def __init__(self,lang):
        self.lang=lang
        self.i=['en','da'].index(lang)
        self.folder=Path(lang)
        self.folder.mkdir(exist_ok=True)
        self.dict=load(lang+'.json')
        for line in (LOCALES/'interface.txt').read_text(encoding='utf-8').splitlines():
            if line.strip():
                source,*pair=line.split('|')
                assert len(pair)==2,line
                self.dict[source]=pair[self.i]
        breed_data=load('breeds.json')
        self.labels={key:value[self.i] for key,value in breed_data['labels'].items()}
        self.names=breed_data['names']
        self.missing=set()
        self.pages={}
        self.groups=[self.tr(g) for g in GRUPOS]

    def tr(self,text):
        original=clean(text)
        if original in self.dict:
            return self.dict[original]
        if not re.search(r'[a-zA-Záéíóúñ]',original):
            return original
        if original.startswith('Dato '):
            return self.pick('Fact ','Fakta ')+original[5:]
        if re.fullmatch(r'\d+ min de lectura',original):
            return original.split()[0]+self.pick(' min read',' min. læsetid')
        m=re.fullmatch(r'(.+) · (\d+) min',original)
        if m:
            return self.tr(m[1])+' · '+m[2]+self.pick(' min',' min.')
        m=re.fullmatch(r'\d+ · (.+)',original)
        if m:
            return original.split(' · ')[0]+' · '+self.tr(m[1])
        self.missing.add(original)
        return original

    def pick(self,en,da):
        return [en,da][self.i]

    def directory(self,soup,breeds):
        container=soup.select_one('.breed-list')
        details={int(el['id'][1:]):el.extract() for el in container.select('details')}
        result=[]
        for _,n,g,country,section,_,_,_ in breeds:
            name,alias,url=self.breed(n)
            item=details[n]
            origin=self.labels[country] if country else self.tr('Reconocimiento provisional')
            summary=item.summary.span
            summary.clear()
            small=soup.new_tag('small')
            small.string=self.group(g)+' · '+origin
            summary.append(small)
            summary.append(name)
            for el in item.find_all('p'):
                el.decompose()
            for value in [alias,(self.labels.get(section) or self.groups[g])+f' · FCI {n}',self.tr(NOTAS[n]) if n in NOTAS else '']:
                if value:
                    el=soup.new_tag('p')
                    el.string=value
                    item.a.insert_before(el)
            item.a['href']='https://www.fci.be/en/nomenclature/'+url
            item.a.contents[0].replace_with(self.tr('Ficha oficial')+' ')
            result.append((name,item))
        def sortkey(row):
            return row[0].lower().translate(str.maketrans('æøå','{|}'))
        for _,item in sorted(result,key=sortkey):
            container.append(item)

    def breed(self,n):
        values=self.names[str(n)]
        name=values[self.i]
        aliases=[values[2],*values[3].split(' · ')]
        if self.i: aliases.append(values[0])
        alias=' · '.join(dict.fromkeys(x for x in aliases if x and x.casefold()!=name.casefold()))
        return name,alias,values[-1]

    def group(self,g):
        return self.pick('Group ','Gruppe ')+str(g)

    def render(self,slug,url,breeds):
        filename=slug+'.html'
        soup=BeautifulSoup(Path(filename).read_text(encoding='utf-8'),'html.parser')
        soup.html['lang']=self.lang
        soup.select_one('link[rel=canonical]')['href']=url+self.lang+'/'+('' if slug=='index' else filename)
        title=self.tr(soup.title.get_text().removesuffix(' · Allku Yachana'))
        soup.title.string=title+' · Allku Yachana'
        soup.select_one('meta[property="og:title"]')['content']=soup.title.string
        for el in soup.select('meta[name=description],meta[property="og:description"]'):
            el['content']=self.tr(el['content'])
        for el in soup.select('[placeholder],[aria-label],[alt]'):
            for attr in ('alt','placeholder','aria-label'):
                if el.get(attr):
                    el[attr]=self.tr(el[attr])
        for el in soup.select('.language a'):
            lang=el['lang']
            el['href']=('' if lang==self.lang else '../' if lang=='es' else '../'+lang+'/')+filename
        soup.select_one('.language summary').contents[0].replace_with(self.lang.upper()+' ')
        if slug=='index':
            hero=soup.select_one('.hero h1')
            hero.contents[0].replace_with(self.pick('Understand','Forstå din'))
            hero.contents[2].replace_with(self.pick('your dog ','hund '))
            hero.span.contents[0].replace_with(self.pick('better','bedre'))
        if slug=='razas':
            self.directory(soup,breeds)
        flatten(soup)
        for node in soup.body.find_all(string=True):
            if not node.strip() or node.find_parent(['script','style']) or node.find_parent(class_=['breed-list','language','record']) or node.find_parent('h1') and slug=='index':
                continue
            result=self.tr(node)
            node.replace_with((' ' if node[0].isspace() else '')+result+(' ' if node[-1].isspace() else ''))
        for el in soup.select('[href],[src]'):
            attr='href' if el.has_attr('href') else 'src'
            path=el[attr]
            if path=='assets/indice.js':
                el[attr]='indice.js'
            elif path.startswith(('assets/','images/')):
                el[attr]='../'+path
            elif path.startswith('https://www.fci.be/es/'):
                el[attr]=path.replace('/es/','/en/')
            elif 'WSAVA-Global-Nutrition-Toolkit-Spanish.pdf' in path:
                el[attr]=path.replace('-Spanish.pdf','.pdf')
        body=soup.main
        self.pages[filename]=(title,clean((body.article or body).get_text(' ',strip=True)))
        (self.folder/filename).write_text(str(soup).rstrip()+'\n',encoding='utf-8')

    def index(self,index,breeds):
        directory={row[1]:row for row in breeds}
        result=[]
        for name,path,group,words in index:
            if path.startswith('razas.html#r'):
                n=int(path.split('#r')[1])
                name,alias,_=self.breed(n)
                _,_,g,country,section,*_=directory[n]
                group=self.pick('Breed','Race')+' · '+self.group(g)
                text=' '.join((alias,self.labels.get(country,''),self.labels.get(section,''),self.groups[g],str(n)))
            else:
                name,group=self.tr(name),self.tr(group)
                if '#' in path:
                    text=self.tr(words)
                elif words:
                    text=' '.join(sorted(set(re.findall(r'[^\W\d_]{3,}',self.pages[path][1].lower()))))
                else:
                    text=''
            result.append([name,path,group,text])
        write_js(self.folder/'indice.js','indice',result)

    def quiz(self,levels,selected,breeds):
        out=[[],[],[]]
        for i in [0,1]:
            for question,*answers in levels[i]:
                q=question.removeprefix('¿Qué término corresponde a esta definición? ')
                term=self.pick('Which term fits this definition? ','Hvilket begreb passer til definitionen? ') if q!=question else ''
                out[i].append([term+self.tr(q),*[self.tr(a) for a in answers]])
        for _,n,g,*_ in breeds:
            if n in selected:
                name=self.breed(n)[0]
                q=self.pick(f'Which FCI group does the {name} belong to?',f'Hvilken FCI-gruppe tilhører racen {name}?')
                out[2].append([q,self.groups[g],*[self.groups[(g-1+j)%10+1] for j in (2,5,7)]])
        for level in out:
            for q in level:
                if len(set(q))!=5 or not all(q):
                    self.missing.add('Invalid quiz options: '+str(q))
        write_js(self.folder/'quiz-questions.js','preguntas',out)

def translate_site(pages,index,breeds,levels,selected,url):
    for lang in ('en','da'):
        loc=Locale(lang)
        for slug in pages:
            loc.render(slug,url,breeds)
        loc.index(index,breeds)
        loc.quiz(levels,selected,breeds)
        if loc.missing:
            print(lang,'missing',len(loc.missing))
            raise ValueError('\n'.join(sorted(loc.missing)))
        print(lang,len(pages))
