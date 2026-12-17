"""Bibliographic records are kept in the language of publication."""
from html import escape
from recursos import FUENTES

BOOKS = {
 'acvb':('American College of Veterinary Behaviorists',2014,'Decoding Your Dog','Houghton Mifflin Harcourt','9780547738918'),
 'bender':('Allie Bender & Emily Strong',2019,'Canine Enrichment for the Real World','Dogwise Publishing','9781617812682'),
 'horowitz':('Alexandra Horowitz',2009,'Inside of a Dog: What Dogs See, Smell, and Know','Scribner','9781416588276'),
 'cog':('Alexandra Horowitz (ed.)',2014,'Domestic Dog Cognition and Behavior: The Scientific Study of Canis familiaris','Springer','9783642539930'),
 'mcconnell':('Patricia B. McConnell',2002,'The Other End of the Leash','Ballantine Books','9780307489180'),
 'miklosi':('Ádám Miklósi',2015,'Dog Behaviour, Evolution, and Cognition','Oxford University Press · 2nd ed.','9780191045721'),
 'overall':('Karen L. Overall',2013,'Manual of Clinical Behavioral Medicine for Dogs and Cats','Mosby / Elsevier','9780323008907'),
 'bat':('Grisha Stewart',2016,'Behavior Adjustment Training 2.0: New Practical Techniques for Fear, Frustration, and Aggression in Dogs','Dogwise Publishing','9781617811746'),
 'shelter':('Emily Weiss, Heather Mohan-Gibbons & Stephen Zawistowski (eds.)',2015,'Animal Behavior for Shelter Veterinarians and Staff','Wiley-Blackwell','9781118711118')
}
STUDIES={
 'ancient':('A. Bergström et al.',2020,'Origins and genetic legacy of prehistoric dogs','Science, 370(6516), 557–564','10.1126/science.aba9572'),
 'juego':('S.-E. Byosiere et al.',2016,'Investigating the function of play bows in adult pet dogs (Canis lupus familiaris)','Behavioural Processes, 125, 106–113','10.1016/j.beproc.2016.02.007'),
 'rastro':('P. G. Hepper & D. L. Wells',2005,'How many footsteps do dogs need to determine the direction of an odour trail?','Chemical Senses, 30(4), 291–298','10.1093/chemse/bji023'),
 'kaminski':('J. Kaminski et al.',2019,'Evolution of facial muscle anatomy in dogs','PNAS, 116(29), 14677–14681','10.1073/pnas.1820653116'),
 'morrill':('K. Morrill et al.',2022,'Ancestry-inclusive dog genomics challenges popular breed stereotypes','Science, 376(6592), eabk0639','10.1126/science.abk0639')
}
FUENTES.update({
 'dkk':('Dansk Kennel Klub · Nombres de razas en danés e inglés (PDF)','https://www.dkk.dk/uploads/documents/Udstilling-Events/For-arrang%C3%B8rer/Gruppeliste-til-katalog-2026-FCI-og-NKU.pdf'),
 'cornell':('Universidad de Cornell · Problemas respiratorios en perros braquicéfalos','https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-information/brachycephalic-obstructive-airway-syndrome-boas')
})
RESOURCES=[k for k in FUENTES if k not in BOOKS and k not in STUDIES]

def citation(k,full):
    anchor=f'fuentes.html#{k}'
    if k in BOOKS or k in STUDIES:
        author,year,title,publisher,number=(BOOKS if k in BOOKS else STUDIES)[k]
        label=f'{escape(author)} ({year}). <cite lang="en">{escape(title)}</cite>.'
        if full:
            if k in BOOKS:
                assert sum(int(x)*(3 if i%2 else 1) for i,x in enumerate(number))%10==0
                ref=f'<a href="https://books.google.com/books?vid=ISBN{number}">ISBN {number}</a>'
                if k=='cog':ref+=' · <a href="https://doi.org/10.1007/978-3-642-53994-7">DOI</a>'
            else:
                ref=f'<a href="https://doi.org/{number}">DOI {number}</a> · <a href="{FUENTES[k][1]}">PubMed</a>'
            return f'<div class="record" lang="en">{label} {publisher}.<br>{ref}</div>'
        return f'<a class="record" href="{anchor}" lang="en">{label}</a>'
    label,url=FUENTES[k]
    return f'<a href="{url if full else anchor}">{label}</a>'

def citations(keys,full=False):
    items=[]
    for k in keys:
        itemid=f' id="{k}"' if full else ''
        items.append(f'<li{itemid}>{citation(k,full)}</li>')
    return '<ul class="sources">'+''.join(items)+'</ul>'

def bibliography():
    return f"""<div class="chapters"><a href="#libros">Libros</a><a href="#estudios">Estudios</a><a href="#recursos">Recursos profesionales</a></div>
<h2 id="libros">Libros y manuales</h2><p>Los títulos se muestran en su idioma original. La edición en español de la obra de Alexandra Horowitz se titula «En la mente de un perro», con traducción de Roc Filella Escolà.</p>
{citations(BOOKS,True)}
<h2 id="estudios">Estudios científicos</h2><p>El DOI identifica la publicación original. PubMed ofrece la referencia y el resumen del estudio.</p>
{citations(STUDIES,True)}
<h2 id="recursos">Recursos profesionales</h2>{citations(RESOURCES,True)}"""
