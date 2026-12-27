#!/usr/bin/env python3
"""Build the human user-guide layer over the existing static knowledge base.

Preserves old addresses, catalog anchors, quizzes and browser progress IDs.
No network, account actions or generation calls. Re-running is idempotent.
"""
from pathlib import Path
import copy, hashlib, html, json, re
from lxml import html as LH
from user_guide_content import GUIDES, ROLE_LESSONS, ROLE_RESULTS, TEXT_RESULTS, MODEL_FAMILIES, SUPPLEMENTS

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/knowledge-base'
WORK=ROOT/'work/human-kb'
E=lambda x:html.escape(str(x),quote=True)
import learning_path as learn, model_paths
import visual_lessons as vis
learn.upgrade(GUIDES)
BY_FILE={g['file']:g for g in GUIDES}
DISPLAY={f:vis.match(vis.prepare(g),BY_FILE["video-first.html"]) for f,g in BY_FILE.items()}
VERSION=hashlib.sha256((Path(__file__).read_bytes()+Path(vis.__file__).read_bytes()+Path(learn.__file__).read_bytes()+Path(model_paths.__file__).read_bytes()+Path(__file__).with_name('user_guide_content.py').read_bytes()+(OUT/'revision.js').read_bytes())).hexdigest()[:12]
CAT_DATA=Path(__file__).with_name('user-guide-catalog.json')

def fragment(s):return LH.fragment_fromstring(s)
def p(s):return '<p>'+E(s)+'</p>'
def a(href,label):return '<a class="button" href="'+E(href)+'">'+E(label)+'</a>'
def query(s,id,mode='text'):return '<pre id="'+E(id)+'" data-mode="'+E(mode)+'">'+E(s)+'</pre><button type="button" class="primary copy-button" data-copy="'+E(id)+'">Копировать запрос</button>'
def screenshot(file,caption):
    assert (ROOT/'outputs/assets'/file).is_file(),file
    return '<figure class="module-screen"><img loading="lazy" src="../assets/'+E(file)+'" alt="'+E(caption)+'"><figcaption>'+E(caption)+'</figcaption><button type="button" class="image-expand" data-preview>Увеличить изображение</button></figure>'
def saved_media(file,caption):
    src=file if file.startswith('../') else '../assets/'+file
    assert (OUT/src).resolve().is_file(),src
    ext=Path(src).suffix
    if ext=='.mp4':inner='<video controls preload="metadata" playsinline aria-label="'+E(caption)+'"><source src="'+E(src)+'" type="video/mp4"></video>'
    elif ext in ('.mp3','.wav'):inner='<audio controls preload="metadata" aria-label="'+E(caption)+'"><source src="'+E(src)+'"></audio>'
    else:inner='<img loading="lazy" src="'+E(src)+'" alt="'+E(caption)+'">'
    return '<figure class="module-screen">'+inner+'<figcaption>'+E(caption)+'</figcaption></figure>'

def worked(c,id,number,fold=False):
    title='Пример '+str(number)+'. '+c['title']
    start='<details class="human-example"><summary>'+E(title)+'</summary>' if fold else '<section class="human-example"><h2>'+E(title)+'</h2>'
    mode=c.get('mode','text')
    tool={'text':'Текст','image':'Фото','video':'Видео','audio':'Создать песню'}[mode]
    followup_mode=c.get('followup_mode',mode)
    next_tool={'text':'Текст','image':'Фото','video':'Видео','audio':'Создать песню'}[followup_mode]
    next_label='Следующий шаг в «'+next_tool+'»' if followup_mode!=mode else 'Следующий вариант описания' if mode=='audio' else 'Вариант для повторной попытки' if mode!='text' else 'Следующее сообщение'
    return start+p(('Откройте «Все инструменты» → ' if mode=='audio' else 'Откройте ' )+'«'+tool+'».'+(' Для повторной попытки внесите правку в исходное описание.' if mode in ('video','image') and len(c['followup'])<len(c['prompt']) else ''))+'<h3>Запрос для этого примера</h3>'+query(c['prompt'],id,mode)+'<div class="human-result"><h3>Как может выглядеть результат</h3>'+p(c['result'])+'</div><h3>Что здесь полезно</h3>'+p(c['why'])+'<h3>'+E(next_label)+'</h3>'+query(c['followup'],id+'-edit',followup_mode)+('</details>' if fold else '</section>')

def show(keys):
    out=''
    for key in keys.split():
        path,label=vis.media(key)
        out+=(saved_media if path.startswith('../') else screenshot)(path,label)
    return out

def practice_case(c,k,num):
    title=E(c['title'])
    tag='section' if num==1 else 'details'
    h='h2' if num==1 else 'summary'
    s='<'+tag+' class="human-example"><'+h+'>'+str(num)+'. '+title+'</'+h+'>'
    id=k+'-case-'+str(num)
    mode=c['mode']
    label={'image':'Фото','video':'Видео','audio':'Создать песню','text':'Текст'}[mode]
    s+=show(c.get('insert',''))
    name=c.get('source','')
    s+='<h3>'+E(label+' · '+(name or 'запрос'))+'</h3>'+query(c['prompt'],id,mode)
    after=vis.MORE.get(k,'') if num==1 else ''
    if k in ["051","video-first","seed-09"] and num==1:after='bad'
    s+=show(after)
    s+='<div class="human-result"><p><strong>'+('Разбор.' if name else 'Ориентир.')+'</strong> '+E(c['result'])+' '+E(c['why'])+'</p></div>'
    label=c.get('second','Следующее сообщение' if mode=='text' else 'Попробуйте другой вариант')
    s+='<h3>'+E(label)+'</h3>'+query(c['followup'],id+'-edit',c.get('followup_mode',mode))
    if k=='seed-01' and num==1:s+=show('silent')+p('Готовый пример без реплики снят в Kling по отдельному запросу. Точный текст есть в уроке об аватарах.')
    if after=='bad':s+=show('better')
    return s+'</'+tag+'>'

def article_body(g):
    k=g['file'][:-5]
    s='<article class="kb-article human-guide" data-page="'+g['file']+'"><h1>'+E(g['title'])+'</h1><p class="lead">'+E(g['intro'])+'</p>'
    s+=show(k)
    if k=='072':s+=show('song1 song2')
    if k=='seed-01':s+='<details><summary>Что не получилось?</summary>'+p('Вместо чёткой русской фразы слышны искажённые слова. Изображение подходит, звук нужно заменить. Сравните второй и третий примеры в уроке об аватарах.')+a('avatar-guide.html','Сравнить дубли')+'</details>'
    s+=show(vis.PRE.get(k,''))
    files=vis.SOURCES.get(k,[])
    for j,f in enumerate(files):
        path=f if f.startswith('../') else '../assets/'+f
        labels={'organizer-master.png':'Товар спереди','organizer-top.png':'Вид сверху','organizer-detail.png':'Крупный план','praktika-master.jpg':'Портрет ведущей','practice/last-frame.jpg':'Стоп-кадр на 4,7 с','organizer-wrong-four.png':'Фото с ошибкой','../media/praktika-silent.mp4':'Движение ведущей'}
        s+='<p class="source-file">'+a(path,'Открыть исходник · '+labels.get(f,str(j+1)))+'</p>'
    s+='<h2>Как повторить</h2>'
    s+=a('https://moleculai.ru/dashboard'+g.get('dashboard','/video' if g['cases'][0]['mode']=='video' else ''),'Открыть Молекулу')
    if k=='seed-01':
        for i,x in enumerate(g['steps']):s+=p(str(i+1)+'. '+x)+show(['search','sound-off settings',''][i])
    else:
        s+='<ol class="action-steps">'+''.join('<li>'+E(x)+'</li>' for x in g['steps'])+'</ol>'
        s+=screenshot(*g['screen'])
        if g.get('extra'):s+=screenshot(*learn.screen(g['extra']))
    for i,c in enumerate(g['cases'],1):s+=practice_case(c,k,i)
    q,answer=g['check']
    if answer not in g['errors']:s+='<details class="human-trouble"><summary>Если результат не подходит</summary>'+''.join(p(x) for x in g['errors'])+'</details>'
    if g['terms']:s+='<details><summary>Что означают термины</summary>'+''.join('<p><strong>'+E(word)+'</strong> — '+E(v)+'</p>' for word,v in g['terms'])+'</details>'
    s+='<h2>Ваша очередь</h2>'+p(g['practice'])+'<details class="self-test"><summary>'+E(q)+'</summary>'+p(answer)+'</details><h2>Куда дальше</h2><div class="actions">'+''.join(a(h,l) for h,l in g['next_links'])+'</div></article>'
    result=fragment(s)
    if g['file']=='008.html':result.xpath('./h2')[0].set('id','video-prices')
    return result

def add_examples(docs):
    highlights={'video-seedance-20-mini':('focus','seed-01'),'img-nb2-lite':('clean-source','image-first'),'video-kling-21-standard':('test','video-first')}
    for ref,(key,page) in highlights.items():
        body=docs['004.html'].get_element_by_id('catalog-'+ref).xpath('./div')[0]
        body.insert(1,fragment('<div class="visual-sample">'+show(key)+a(page+'.html','Посмотреть результат и запрос')+'</div>'))
    for n,key in {3:'ad',4:'021-karusel',5:'service',7:'010',15:'interview',19:'figures',20:'delivery',21:'card',22:'help-common',25:'019',27:'video-story',28:'expense',29:'text-study',35:'text-translation',37:'pitch',41:'text-business'}.items():
        body=docs['005.html'].get_element_by_id('catalog-molecula-role-%02d'%n).xpath('./div')[0]
        body.insert(1,fragment('<div class="visual-sample"><h2>Образец для разбора</h2>'+show(key)+'</div>'))
    for k,key in vis.modules.items():
        d=docs.get(k+'.html')
        if d is None or not d.xpath('//article'):continue
        article=d.xpath('//article')[0]
        for old in article.xpath('./div[@class="visual-sample"]'):article.remove(old)
        anchor=article.xpath('./p[contains(@class,"lead")]|./h1')[-1]
        article.insert(article.index(anchor)+1,fragment('<div class="visual-sample">'+show(key)+'</div>'))


SECTIONS=[
('Курс по Seedance','video.png',['seedance.html']+[g['file'] for g in learn.LESSONS]),
('С чего начать','start.svg',['tools.html','003.html','choose-model.html','010.html','019.html','trends-guide.html','008.html','help-common.html']),
('Текст и языковые модели','text.png',['slides-workshop.html','menu-workshop.html','text-life.html','text-study.html','text-resume.html','text-translation.html','text-business.html','text-presentation.html','021-karusel.html','021.html','021-plan.html','022.html','017.html','025.html','026.html','027.html']),
('Изображения','image.png',['cards-workshop.html','try-on.html','layers.html','image-first.html','photo-styles.html','042.html','image-marketplace.html','041.html','043.html','image-series.html','046.html','040.html','044.html','045.html','048.html']),
('Видео','video.png',['video-first.html','video-templates.html','051.html','video-story.html','059.html','060.html','065.html','067.html','068.html']),
('Аватары','avatar.svg',['avatar-guide.html','043-pasport.html','066.html']),
('Аудио','audio.png',['voice-workshop.html','transcript.html','072.html','audio-lyrics.html','074.html','075.html','073.html']),
('Роли','roles.svg',['005-start.html','005.html']),
('Проекты и файлы','folder.png',['006.html','007.html','009.html']),
]

def all_titles(docs):return {f:''.join(d.xpath('//article/h1')[0].itertext()) for f,d in docs.items() if d.xpath('//article/h1')}

def nav(current,titles,models,roles):
    # Use only observed, existing design assets; SVG filenames vary in the older theme.
    def icon(name):
        path=ROOT/'outputs/assets/figma-ui'/name
        return '<img class="nav-icon" src="../assets/figma-ui/'+E(name)+'" alt="">' if path.exists() else ''
    def navlink(file,title):return '<a href="'+E(file)+'"'+(' aria-current="page"' if current==file else '')+'>'+E(title)+'</a>'
    s='<aside id="learning-menu" class="sidebar kb-sidebar"><a class="kb-brand" href="index.html" aria-label="Молекула: база знаний"><img class="brand-symbol" src="../assets/figma-ui/logo-symbol.png" alt=""><img class="brand-wordmark" src="../assets/figma-ui/logo-wordmark.png" alt="Молекула"></a><button class="nav-close" aria-label="Закрыть меню">×</button><nav class="kb-quick-nav" aria-label="Быстрые переходы">'+navlink('index.html','База знаний')+navlink('seed-01.html','Первое занятие')+'</nav><nav class="kb-tree" aria-label="Оглавление">'
    for label,ico,files in SECTIONS:
        active=current in files or (current=='004.html' and label=='Текст и языковые модели')
        s+='<details class="kb-tree-branch"'+(' open' if active else '')+'><summary><span class="tree-chevron">›</span>'+icon(ico)+E(label)+'</summary><div class="kb-tree-children">'
        for f in files:
            if f in titles:s+=navlink(f,titles[f])
        kind={'Текст и языковые модели':'Текст','Изображения':'Картинки','Видео':'Видео','Аудио':'Аудио'}.get(label)
        if kind:
            s+='<details class="kb-tree-branch"><summary><span class="tree-chevron">›</span>Модели</summary><div class="kb-tree-children">'
            for m in models:
                if m['category']==kind and not m.get('archive'):s+=navlink('004.html#catalog-'+m['id'], 'Молли 1.0' if m['id']=='text-molecula' else m['name'])
            s+='</div></details>'
        if label=='Роли':
            for cat in ['Соцсети','Тексты','Продажи','Аналитика','Работа','Про себя']:
                s+='<details class="kb-tree-branch"><summary><span class="tree-chevron">›</span>'+E(cat)+'</summary><div class="kb-tree-children">'
                for r in roles:
                    if r['category']==cat:s+=navlink('005.html#catalog-'+r['id'],r['name'])
                s+='</div></details>'
        s+='</div></details>'
    s+='<details class="kb-tree-branch"'+(' open' if current.startswith('module-') or current=='program.html' else '')+'><summary><span class="tree-chevron">›</span>'+icon('modules.svg')+'Практика для бизнеса</summary><div class="kb-tree-children">'+navlink('program.html','Выбрать практическую задачу')
    for n in range(1,10):
        f=f'module-{n:02d}.html';s+='<details class="kb-tree-branch"'+(' open' if current.startswith(f'module-{n:02d}') else '')+'><summary><span class="tree-chevron">›</span>'+E(titles[f])+'</summary><div class="kb-tree-children">'+navlink(f,'Обзор')
        for j in range(1,4):
            f=f'module-{n:02d}-{j}.html';s+=navlink(f,titles[f])
        s+='</div></details>'
    s+='</div></details>'+navlink('reference.html','Все инструкции')+'</nav><nav class="platform-nav" aria-label="Молекула"><a href="https://moleculai.ru/">Главный сайт ↗</a><a href="https://moleculai.ru/chat">ИИ-чат ↗</a><a href="https://moleculai.ru/tools">Инструменты ↗</a><a href="https://moleculai.ru/dashboard">Открыть кабинет ↗</a></nav></aside>'
    return fragment(s)

def directory_article(title,intro,items):
    return fragment('<article class="kb-article human-guide"><h1>'+E(title)+'</h1><p class="lead">'+E(intro)+'</p><div class="directory-grid">'+''.join('<a class="directory-card" href="'+E(f)+'"><h2>'+E(t)+'</h2><p>'+E(note)+'</p></a>' for f,t,note in items)+'</div></article>')

def grid(cards):
    return '<div class="directory-grid">'+''.join('<a class="directory-card" href="'+E(f)+'"><h2>'+E(title)+'</h2><p>'+E(note)+'</p></a>' for f,title,note in cards)+'</div>'

def home():
    title,desc,label,f=learn.START
    return fragment('<article class="kb-article human-guide"><h1>'+learn.HOME+'</h1><p class="lead">'+learn.LEAD+'</p><section class="first-step"><h2>'+title+'</h2>'+p(desc)+'<a class="button primary" href="'+f+'">'+label+'</a></section>'+show('home')+'<h2>Что вы хотите сделать?</h2>'+grid(learn.CARDS)+'</article>')

def path_page():
    s='<article class="kb-article human-guide"><h1>Реклама в Seedance</h1><p class="lead">15 занятий. Соберите 12-секундную историю для мастерской керамики или подготовьте раскадровку без запуска видео.</p>'
    s+=a('seed-01.html','Посмотреть первый дубль')+show('course')+p('Для первого занятия хватит пяти секунд видео. Затем выберите три кадра с кружкой и напишите по одному движению для каждого. Можно пройти весь разбор без платных запусков.')
    for name,first,last,desc in learn.PHASES:
        s+='<h2>'+E(name)+'</h2>'+p(desc)+grid([(g['file'],g['title'],g['intro']) for item in learn.LESSONS[first-1:last] for g in [DISPLAY[item['file']]]])
    return fragment(s+'<h2>Итоговая работа</h2>'+p('Покажите три плана без комментариев. Зритель узнаёт предмет, понимает действие и видит одну и ту же кружку. Проверьте длительность, отсутствие лишних деталей и совпадение звука с жестом. Вернитесь к нужному занятию, если нарушено хотя бы одно условие.')+a('module-07.html','Повторить на другом товаре')+'</article>')

def tools_page():
    s='<article class="kb-article human-guide"><h1>Где найти инструмент</h1><p class="lead">В кабинете нажмите «Все инструменты». Введите название в поиск или откройте вкладку. Частые инструменты можно закрепить. Для некоторых действий нужно войти.</p>'+a('https://moleculai.ru/dashboard/tools','Каталог Молекулы')
    for title,(pic,items) in learn.TOOLS.items():
        s+='<h2>'+title+'</h2>'
        if pic:s+=screenshot(*learn.screen(pic))
        s+=grid([(f+'.html',name,note) for name,note,f in items])
    return fragment(s+'</article>')

def model_case(p):
    category=p['category'];id=p['id']
    if id.startswith('text-model-'):result=TEXT_RESULTS[int(id.rsplit('-',1)[1])-1]
    elif id=='text-molecula':result=TEXT_RESULTS[0]
    elif category=='Картинки':result='Ожидается изображение: '+p['description']+' Сравните его с исходником. '+p['check']
    elif category=='Видео':result='Ожидается короткий план: '+p['description']+' '+p['check']
    else:result='Ожидается музыкальный вариант для прослушивания. '+p['check']
    return dict(title=p['task'],prompt=p['prompt'],result=result,
                why='В этом примере важны конкретные исходные сведения: '+p['input'],
                followup=('Сохрани главный предмет и ракурс. Сделай фон спокойнее, без новых объектов.' if category=='Картинки' else 'Сделай движение камеры спокойнее. Сохрани исходный объект, свет и действие.' if category=='Видео' else 'Сделай следующую версию короче и проще, сохрани исходные сведения.' if category=='Текст' else 'Сделай музыкальную фактуру проще, сохрани настроение и отсутствие вокала.'))

def model_examples(m,index):
    category=m['category'];id=m['id'];first=model_case(m)
    if category=='Текст':
        refs=['003.html','text-life.html','text-study.html','text-resume.html','text-translation.html','text-presentation.html','010.html','007.html']
        g=BY_FILE[refs[index%len(refs)]];examples=[copy.deepcopy(g['cases'][index%3]),copy.deepcopy(BY_FILE[refs[(index+3)%len(refs)]]['cases'][(index+1)%3])]
    elif category=='Картинки':
        ref='042.html' if 'editor' in id or 'nb-pro' in id or 'sunburst' in id else '041.html' if 'ideogram' in id else 'image-first.html' if 'midjourney' in id or 'flux' in id or 'grok' in id else 'photo-styles.html'
        examples=[copy.deepcopy(BY_FILE[ref]['cases'][0]),copy.deepcopy(BY_FILE[ref]['cases'][2])]
    elif category=='Видео':examples=[copy.deepcopy(BY_FILE['video-first.html']['cases'][1]),copy.deepcopy(BY_FILE['051.html']['cases'][0])]
    else:
        examples=[copy.deepcopy(BY_FILE['072.html']['cases'][1]),dict(title='Спокойный трек для самостоятельного слушания',prompt='Инструментальная ambient-композиция для тихого вечера. Мягкий синтезатор, редкие ноты фортепиано, медленное развитие, плавные переходы. Без вокала, ударных и резкого финала. Музыка спокойная, с ощущением пространства.',result='Ожидается отдельный спокойный трек без слов. Прослушайте переходы и окончание: они должны поддерживать выбранное настроение.',why='Назначение отличается от рекламной подложки: здесь музыку слушают самостоятельно. Темп и фактура описаны явно.',followup='Спокойная инструментальная ambient-композиция для тихого вечера. Только мягкий синтезатор и редкие ноты фортепиано, ещё меньше событий, плавное развитие. Без вокала, ударных и резкого окончания.',mode='audio')]
    cases=[first]+examples
    first['mode']={'Текст':'text','Картинки':'image','Видео':'video','Аудио':'audio'}[category]
    if category=='Аудио':first['followup']=BY_FILE['072.html']['cases'][0]['followup']
    return cases

def enrich_models(doc,models):
    # Remove the older ultra-short introduction; keep filter and catalog elements intact.
    old=doc.xpath('//section[contains(@class,"model-family-guide")]')
    if old:old[0].getparent().replace(old[0],fragment('<section class="model-family-guide"><h2>Сначала выберите инструмент</h2><p>В карточке модели есть объяснение, входные материалы и три примера. Сначала выберите нужный результат, затем откройте один подходящий пункт. Это учебные сценарии, а не сравнительный тест скорости или качества всех версий.</p><div class="actions">'+a('choose-model.html','Как выбирать')+a('image-first.html','Первое изображение')+a('video-first.html','Первое видео')+a('072.html','Первая музыка')+'</div></section>'))
    doc.xpath('//article/h1')[0].text='Модели Молекулы: возможности и примеры'
    for old in doc.xpath('//details[starts-with(@id,"catalog-picker-")]'):old.getparent().remove(old)
    box=doc.xpath('//div[@class="catalog-list"]')[0]
    doc.get_element_by_id('catalog-count').text=str(len(models))+' карточек'
    doc.xpath('//article/p')[0].text='Названия из кабинета и учебные задания. Выберите тип результата, затем проверьте входные файлы и параметры своей версии. Прежние варианты помечены в карточках.'
    for i,m in enumerate(models):
        if 'cases' in m:
            box.append(fragment('<details class="catalog-item" id="catalog-'+m['id']+'" data-catalog-kind="'+m['category']+'"><summary><span class="tag purple">'+m['category']+'</span><span><strong>'+E(m['name'])+'</strong><small>'+E(m['task'])+'</small></span><span class="catalog-arrow">↓</span></summary><div class="catalog-body"></div></details>'))
        id='catalog-'+m['id'];el=doc.get_element_by_id(id)
        name='Молли 1.0' if m['id']=='text-molecula' else m['name']
        if m['id'] in ('text-molecula','text-model-15'):el.xpath('./summary//strong')[0].text=name
        family=next((value for key,value in sorted(MODEL_FAMILIES.items(),key=lambda kv:-len(kv[0])) if name.startswith(key)),None)
        if m['id']=='text-molecula':family='Универсальный помощник Молекулы из списка текстовых моделей. Задачу можно описать обычными словами; для первого опыта начните с текста.'
        if 'cases' in m:family=m['description']
        if name=='GPT 6 Luna':family='Для повседневных задач, коротких текстов и вопросов. Начните с одного сообщения.'
        if m.get('archive'):
            family='Прежний вариант. При сверке меню точного названия не было. Для упражнения выберите текущий вариант в разделе «Как выбирать».'
            el.xpath('./summary//small')[0].text='Прежняя версия · '+m['task']
        assert family,name
        intro=name+'. '+family
        mode={'Текст':'Текст','Картинки':'Фото','Видео':'Видео','Аудио':'Аудио'}[m['category']]
        output={'Текст':'Ответ в чате: письмо, объяснение, таблица или план.','Картинки':'Изображение для проверки и сохранения.','Видео':'Короткий клип, который нужно просмотреть целиком.','Аудио':'Музыкальный трек для прослушивания.'}[m['category']]
        route='Кабинет → «'+mode+'» → выбор модели под полем → '+name+'.'
        if mode=='Аудио':route='Все инструменты → «Создать песню». Сверьте доступные варианты после входа.'
        if m.get('archive'):route='Откройте «'+mode+'» и проверьте список доступных версий.'
        if name=='Nano Banana 3 Layers':route='Все инструменты → «Разложить на слои».'
        s='<div class="catalog-body human-catalog"><p>'+E(intro)+'</p><h2>Что получится</h2>'+p(output)+'<h2>Где открыть</h2>'+p(route)+'<h2>Что подготовить</h2>'+p(m['input'])
        if m['category']=='Картинки':s+=p('Опишите объект, расположение и свет. Для конкретного товара приложите фото. Для правки отдельно назовите изменяемое и сохраняемое.')
        elif m['category']=='Видео':s+=p('Нажмите на параметры рядом с названием модели. Длительность, формат, звук и входные материалы могут отличаться у версий. Проверьте доступные поля и цену, затем опишите одно движение.')
        elif m['category']=='Аудио':s+=p('В «Авто» заполните описание. В «Детальном» слова песни и музыкальный стиль вводятся отдельно. Для инструментального варианта выберите «Без вокала».')
        else:s+=p('Задайте адресата и длину ответа. После первой версии можно попросить конкретную правку в том же разговоре.')
        s+=p('Образцы ниже подготовлены для обучения. Фактический ответ выбранной версии может отличаться; оцените его по своей задаче.')
        for n,c in enumerate(m.get("cases") or model_examples(m,i),1):s+=worked(c,id+'-example-'+str(n),n,fold=n>1)
        if m.get('archive'):s+=a('choose-model.html','Как выбирать')
        if name.startswith('Seedance'):s+=a('seedance.html','Пройти курс Seedance')
        s+='<details><summary>Как понять, что пример удался</summary>'+p(m['check'])+p('Если есть расхождение, назовите его в следующем сообщении. Сравнивайте одну правку за раз.')+'</details><div class="actions">'+a('https://moleculai.ru/dashboard','Открыть кабинет')+a('choose-model.html','Как сравнить две модели')+'</div></div>'
        oldbody=el.xpath('./div[contains(@class,"catalog-body")]')[0];oldbody.getparent().replace(oldbody,fragment(s))

def role_case(spec,number):
    title,prompt,result=spec
    return dict(title=title,prompt=prompt,result=result,
                why='Роль получила конкретную ситуацию и форму результата. Сравните ответ с исходными сведениями, затем выберите фрагмент для правки.',
                followup='Сделай ответ проще для человека, который впервые читает этот материал. Исходные числа, условия и порядок сохрани.')

def enrich_roles(doc,roles):
    old=doc.xpath('//section[contains(@class,"role-task-guide")]')
    if old:old[0].getparent().replace(old[0],fragment('<section class="role-task-guide"><h2>Помощник под вашу задачу</h2><p>Роль задаёт способ работы, а исходные сведения передаёте вы. В каждой карточке объясняется назначение и показаны три примера. Можно работать и без роли.</p>'+a('005-start.html','Как открыть чат с ролью')+'</section>'))
    doc.xpath('//article/h1')[0].text='Роли Молекулы: что поручить и какой ответ ждать'
    for role in roles:
        n=int(role['id'].rsplit('-',1)[1]);desc,second,third=ROLE_LESSONS[n];id='catalog-'+role['id']
        el=doc.get_element_by_id(id);oldbody=el.xpath('./div[contains(@class,"catalog-body")]')[0]
        if role.get('prompt'):
            first=dict(title=role.get('document') or 'Первый пример',prompt=re.sub(r'Факт \d+: ','',role['prompt']),result=ROLE_RESULTS[n],why='Ситуация и исходные сведения заданы в запросе. Проверьте, сохранил ли ответ эти условия и помог ли человеку сделать следующий шаг.',followup='Подготовь чистовую версию без комментариев редактора. Сохрани исходные сведения.')
        else:
            # Previously hidden personal roles now get human-readable, non-predictive exercises.
            third_extras={12:('Три идеи заметки','Придумай три заголовка творческой заметки «Семь маленьких радостей». Объясни замысел каждого до одного предложения. Это игра с числом, без прогнозов.', 'Три варианта заголовка для обычной творческой рубрики.'),13:('Звёздная иллюстрация','Помоги описать иллюстрацию вымышленного наблюдателя звёзд: герой у окна с блокнотом, тихий вечер. Дай визуальный запрос без текста и без прогноза событий.', 'Описание художественной сцены, пригодное для дальнейшей работы в «Фото». '),30:('Маленькая проба','Для вымышленного персонажа напиши сцену: он хочет начать рисовать и делает маленькую пробу на открытке. До 80 слов, покажи действие вместо определения типа личности.', 'Короткая художественная сцена с наблюдаемым действием.'),32:('Единицы в записи','В учебной записи написано «йогурт 100 ккал, порция 150 г». Объясни, чего не хватает для расчёта: значение относится к 100 г или всей упаковке? Дай один уточняющий вопрос. Не назначай диету.', 'Уточняющий вопрос о том, к какой массе относится указанная энергия.')}
            first=role_case(third_extras[n],1)
        s='<div class="catalog-body human-catalog"><p>'+E(desc)+'</p><h2>Где открыть</h2>'+p('Кабинет → «Роли» → «'+role['name']+'» → «Начать чат с ролью». Выбор роли также есть рядом с полем сообщения.')+'<h2>Что передать</h2>'+p('Опишите ситуацию, вставьте исходные сведения и скажите, что хотите получить. Выберите один пример ниже и замените его условия своими.')
        s+=p('Это учебные образцы возможных результатов. Роль не знает ваши обстоятельства, пока вы их не описали.')
        for i,c in enumerate([first,role_case(second,2),role_case(third,3)],1):s+=worked(c,id+'-example-'+str(i),i,fold=i>1)
        s+='<details><summary>Если ответ слишком общий</summary><p>Добавьте конкретный эпизод, исходный текст или число. Попросите один нужный результат вместо большого перечня советов.</p></details>'+a('https://moleculai.ru/dashboard/roles','Открыть роли')+'</div>'
        oldbody.getparent().replace(oldbody,fragment(s))
    for el in doc.xpath('//section[contains(@class,"personal-roles")]/h3'):el.text='Для себя и творческих задач'

ROLE_SUPPLEMENT={
'012.html':9,'013.html':10,'014.html':23,'017.html':5,'020.html':22,'021.html':7,
'021-plan.html':18,'022.html':16,'023.html':5,'024.html':37,'025.html':20,
'025-peredacha.html':20,'026.html':15,'026-zadanie.html':15,'026-adaptaciya.html':29,
'027.html':19,'027-dannye.html':19,'027-srednee.html':19,
}

def supplement(doc,file,guide_file=None,indices=(0,1),role_number=None):
    article=doc.xpath('//article')[0]
    # Remove earlier generated supplements before rebuilding.
    for el in article.xpath('./section[contains(@class,"human-supplement")]'):article.remove(el)
    ref=BY_FILE[guide_file or 'text-business.html']
    if role_number:
        desc,c2,c3=ROLE_LESSONS[role_number];examples=[role_case(c2,2),role_case(c3,3)];intro=desc
    else:examples=[copy.deepcopy(ref['cases'][i]) for i in indices];intro=ref['intro']
    if file=='040.html':
        examples=[dict(title='Знак для книжного клуба',prompt='Создай простой знак вымышленного книжного клуба: открытая книга и небольшой круг над ней, один синий цвет, светлый фон, без текста и сложных градиентов. Знак должен читаться маленьким.',result='Ожидается простой растровый эскиз. Он не является автоматически готовым векторным логотипом.',why='Простота помогает оценить идею до доработки фирменного знака.',followup='Убери мелкие детали внутри книги, сохрани силуэт и круг.'),dict(title='Идея названия и знака',prompt='Для вымышленной мастерской керамики предложи три идеи простого знака. Образ: спокойная работа руками, небольшие группы. Для каждой дай форму, один цвет и объяснение. Названия брендов и чужие логотипы не используй.',result='Три текстовые идеи, например миска, отпечаток или простая линия формы. Выбранную идею можно передать в «Фото».',why='Сначала выбирается смысл, затем визуальный эскиз.',followup='Выбери идею миски и подготовь короткий запрос для изображения без надписей.')]
    if file=='044.html':
        examples=[dict(title='Светлая мастерская',prompt='Концепция небольшой мастерской керамики: два рабочих стола, открытые полки, светлые стены, мягкий дневной свет, натуральное дерево. Широкий обзор с уровня глаз. Без людей и надписей. Это визуальная идея, не строительный проект.',result='Ожидается концептуальная сцена с двумя столами. Реальные размеры и конструктивные решения требуют отдельной работы.',why='Назначение и число столов помогают проверить сцену.',followup='Сохрани два стола и свет. Уменьши декоративные предметы на полках.'),dict(title='Тот же интерьер, другой свет',prompt='По приложенной концепции мастерской измени только освещение на мягкий вечерний свет. Сохрани число столов, полки и расположение мебели. Не добавляй новые стены, двери и окна.',result='Ожидается другая атмосфера в прежней планировке.',why='Одна переменная делает сравнение наглядным.',followup='Свет слишком жёлтый. Сделай его нейтральнее, мебель сохрани.')]
    s='<section class="human-supplement"><h2>Ещё два примера этого способа работы</h2>'+p(intro)+p('Образцы ниже подготовлены для обучения; это дополнительные ситуации, а не новые запуски модели.')
    if file in ('040.html','044.html'):
        examples[0]['mode']='image'
        if file=='044.html':examples[1]['mode']='image'
    for i,c in enumerate(examples,2):s+=worked(c,file.removesuffix('.html')+'-extra-'+str(i),i,fold=True)
    s+='<div class="actions">'+a(ref['file'],'Подробное руководство')+'</div></section>'
    # Extra worked examples precede the existing quiz and next-page links.
    stop=article.xpath('./section[contains(@class,"single-check")]|./nav[contains(@class,"page-nav")]|./div[contains(@class,"task-done")]')
    if stop:article.insert(article.index(stop[0]),fragment(s))
    else:article.append(fragment(s))

def refresh_tasks(docs):
    routes=[
    ('Первый контакт','003','Ответьте на запрос, запишите условия бизнеса и передайте разговор коллеге. На следующий день воспроизведите ответ по одной памятке.'),
    ('Диалог с клиентом','text-business','Проверьте, сможет ли клиент принять решение о покупке, записаться на встречу и сообщить о проблеме.'),
    ('Продажа услуги','slides-workshop','Проведите предложение от расчёта до трёх слайдов. Условие приёмки — цена и состав во всех версиях совпадают.'),
    ('Проверка источников','007','Сверьте регламент с исходником, пересчитайте долю и отделите утверждение кандидата от примера его работы.'),
    ('Каталог товаров','cards-workshop','Подготовьте обложку, серию и одну исправленную версию. На каждом кадре пересчитайте детали товара.'),
    ('Визуальное предложение','layers','Соберите два формата и одностраничное предложение. Проверьте, можно ли понять действие по миниатюре.'),
    ('Видео','seedance','Сначала покажите предмет, затем действие. В конце сравните первый и последний кадры. Для подробного разбора откройте курс Seedance.'),
    ('Работа со звуком','voice-workshop','Прослушайте музыку и реплику по отдельности. При проверке ведущего сопоставьте губы и слышимые слова.'),
    ('Заказ и сдача','008','Опишите объём работ и границы правок. Сопоставьте оценку с фактическим расходом и протоколом передачи.')]
    tasks=[
    'Замените уборку на другую услугу. Попросите у клиента ровно два сведения, которые влияют на цену.',
    'Дайте памятку коллеге без истории чата. Пусть назовёт один факт и одно условие, которое ещё нужно уточнить.',
    'Вставьте только согласованные условия в пустой чат. Проверьте, не вернулась ли уже исправленная ошибка.',
    'Уменьшите доступную ширину на один сантиметр и повторите сравнение по трём осям.',
    'Прочитайте анонс вслух. Зачеркните каждое обещание, для которого не найдёте строки в условиях.',
    'Представьте, что у покупателя нет фото. Сохраните вежливый тон и запросите один доступный идентификатор заказа.',
    'Поменяйте объём на одну единицу и пересчитайте итог. Вынесите дополнительные услуги в отдельную строку.',
    'Перенесите проверенный текст в «Все инструменты» → «Создать презентацию». Сравните стоимость на слайдах с предложением.',
    'Уберите одну часть работ. Покажите клиенту, от чего он отказывается и что остаётся в цене.',
    'Закройте регламент и воспроизведите порядок действий. Затем найдите исходную строку для каждого шага.',
    'Поменяйте только число обращений, оставив прежние заказы. Пересчитайте долю и объясните, почему она изменилась.',
    'Замените название работодателя в обезличенном примере. Критерий и уточняющий вопрос должны остаться одинаковыми.',
    'Откройте «Карточка WB и Ozon» → «Фото товара». Сравните товар на снимке сверху с вариантом обложки.',
    'Перенесите подтверждённые подписи во вкладку «Карточка». Оставьте на каждом экране только один ответ покупателю.',
    'Поменяйте фон. Проверьте число секций, швы и тени одновременно на исходнике и новой версии.',
    'Скройте название услуги. Попросите коллегу по одному баннеру назвать действие клиента.',
    'Покажите узкую обложку на телефоне. Заголовок не должен закрывать главный предмет.',
    'Дайте получателю десять секунд. Спросите, что входит в цену и как согласовать предложение.',
    'Сравните положение крайних точек товара в начале, середине и финале. Уменьшите наезд, если пропал край.',
    'Поменяйте два соседних плана местами. Проверьте, осталась ли понятна последовательность действий.',
    'Покажите фрагмент без звука. Зритель должен назвать одно точное действие сотрудника.',
    'Прочитайте реплику на фоне выбранного отрывка. На первом прослушивании выпишите все услышанные числа.',
    'В «Музыка и голос» → «Озвучить текст» перенесите только реплику. Сверьте на слух условие расчёта.',
    'Просмотрите клип сначала без звука, затем со звуком. Отдельно отметьте момент, где губы расходятся со словами.',
    'Уточните, включена ли в услугу вторая смена фона. Если формулировку можно прочитать двояко, перепишите.',
    'Добавьте ещё один круг правок. Пересчитайте время исполнителя и стоимость повторных запусков отдельно.',
    'Попросите получателя найти итог без вашей помощи. Убедитесь, что он может отличить принятую версию от черновика.']
    for f,doc in docs.items():
        for block in doc.xpath('//article/section[@class="practice-transfer"]'):block.getparent().remove(block)
        article=doc.xpath('//article')
        if not article:continue
        article=article[0]
        def attach(title,body,key):
            block=fragment('<section class="practice-transfer"><h2>'+E(title)+'</h2>'+p(body)+a(key+'.html',BY_FILE[key+'.html']['title'] if key+'.html' in BY_FILE else 'Программа курса Seedance')+'</section>')
            before=article.xpath('./section[contains(@class,"human-supplement")]|./nav|./ol[@class="task-menu"]|./div[contains(@class,"actions")]')
            article.insert(article.index(before[0]) if before else len(article),block)
        match=re.match(r'module-(\d+)(?:-(\d))?\.html',f)
        if match:
            n=int(match[1])-1
            name,key,outcome=routes[n]
            if match[2]:
                j=int(match[2])-1
                key={(3,0):'007',(3,2):'text-resume',(4,2):'042',(7,0):'072',(7,2):'avatar-guide'}.get((n,j),key)
                attach('Повторите на своём примере',tasks[n*3+j],key)
            else:
                article.xpath('./p')[1].text=outcome
                article.xpath('./p')[2].text='Сначала откройте первое задание. После трёх заданий вернитесь к цели модуля и проверьте результат без подсказки.'
                attach('Перед практикой',name+'. Прочитайте разбор, если ещё не работали с таким заданием.',key)
        if f=='program.html':article.xpath('./p')[0].text='Начните с первой задачи или выберите нужный модуль. В каждом три задания с исходными данными, примером результата и вопросом для самопроверки.'
        if f=='005.html':
            article.xpath('./p')[0].text='Выберите по задаче. Для проверки роли дайте двум помощникам одинаковые сведения, а затем сравните предложения по точности и объёму правок.'
        if f=='081.html':
            article.xpath('./h1')[0].text='Как проверить новую модель на своей задаче'
            article.xpath('./p')[0].text='Сравните знакомую и новую версии на одном примере. Сохраните оба ответа, фактическую цену и число правок до готовности.'
        if f in ('075.html','066.html','module-08-1.html','module-03-2.html'):
            for node in article.xpath('.//li|.//p'):
                if not node.text:continue
                for start,repl in [('В Молекуле подготовьте музыку на Suno','Для речи откройте «Все инструменты» → «Озвучить текст» или запишите свой голос. Для музыки выберите «Создать песню». Сохраните дорожки отдельно. Сведение проверьте в своём редакторе.'),
                                  ('Откройте «Аудио»,','Выберите «Все инструменты» → «Создать песню». Найдите доступную версию и отключите вокал.'),
                                  ('Откройте «Аудио» →','Сравните фактическую стоимость на экране до запуска. Для упражнения можно просто прослушать сохранённый пример.'),
                                  ('Разместите тексты в трёх слайдах редактора','Откройте «Все инструменты» → «Создать презентацию», перенесите согласованную структуру. Убедитесь, что расчёт и состав работ видны на телефоне.')]:
                    if node.text.startswith(start):node.text=repl
                node.text=node.text.replace('Отдельной кнопки синхронизации губ в кабинете нет.','Для упражнения нужен готовый файл со звуком.')
    for item in docs['005.html'].xpath('//details[contains(@class,"catalog-item")]'):
        body=item.xpath('./div')[0]
        for node in body.xpath('./details[@class="role-review"]'):body.remove(node)
        sample=body.xpath('.//section[@class="human-example"]//div[@class="human-result"]/p')[0]
        body.append(fragment('<details class="role-review"><summary>Самопроверка. Какой результат принять в первом примере?</summary>'+p('Сначала сформулируйте критерий своими словами. Сравните с ориентиром для этой роли.')+p(''.join(sample.itertext()))+'</details>'))


def main():
    WORK.mkdir(exist_ok=True,parents=True)
    docs={f.name:LH.parse(str(f)).getroot() for f in OUT.glob('*.html')}
    template=copy.deepcopy(docs['003.html'])
    catalogs=json.loads(CAT_DATA.read_text())
    models=catalogs['models'];roles=catalogs['roles']
    model_paths.expand(models,BY_FILE)
    for key,builder in [('tools.html',tools_page),('seedance.html',path_page)]:
        doc=copy.deepcopy(template);old=doc.xpath('//article')[0];old.getparent().replace(old,builder());docs[key]=doc
    for g in DISPLAY.values():
        doc=docs.get(g['file'])
        if doc is None or not doc.xpath('//article'):doc=copy.deepcopy(template)
        old=doc.xpath('//article')[0]
        old.getparent().replace(old,article_body(g));docs[g['file']]=doc
    old=docs['index.html'].xpath('//article')[0];old.getparent().replace(old,home())
    program=docs['program.html'].xpath('//article')[0]
    program.xpath('./h1')[0].text='Практика для бизнеса'
    if not program.xpath('./details[contains(@class,"portable-progress")]'):
        program.append(fragment('<details class="portable-progress" data-learning-portable><summary>Сохранить или восстановить отметки заданий</summary><p>В статической версии отметки сохраняются в этом браузере. Для переноса скопируйте код.</p><pre id="learning-progress-code" data-learning-code></pre><button data-copy="learning-progress-code">Копировать код</button><label for="learning-progress-import-text">Сохранённый код</label><input id="learning-progress-import-text" data-learning-import-code autocomplete="off"><button data-learning-import>Восстановить отметки</button><p data-learning-message role="status"></p></details>'))
    enrich_models(docs['004.html'],models);enrich_roles(docs['005.html'],roles)
    for f,(ref,indices) in SUPPLEMENTS.items():
        if f in BY_FILE:continue
        supplement(docs[f],f,ref,indices,ROLE_SUPPLEMENT.get(f))
    # Add matched examples to each of the 27 preserved business exercises.
    task_overrides={
        (4,3):('text-resume.html',(1,2),15),
        (8,2):('avatar-guide.html',(1,2),None),
        (8,3):('avatar-guide.html',(0,2),None),
        (9,2):('008.html',(0,2),28),
        (9,3):('text-business.html',(1,2),23),
        (6,3):('text-presentation.html',(0,1),None),
    }
    for n in range(1,10):
        refs={1:'003.html',2:'text-business.html',3:'text-presentation.html',4:'007.html',5:'image-marketplace.html',6:'image-first.html',7:'video-first.html',8:'072.html',9:'image-marketplace.html'}
        for j in range(1,4):
            ref,indices,rn=task_overrides.get((n,j),(refs[n],(j%3,(j+1)%3),None))
            supplement(docs[f'module-{n:02d}-{j}.html'],f'module-{n:02d}-{j}.html',ref,indices,rn)
    refresh_tasks(docs)
    add_examples(docs)
    titles=all_titles(docs)
    # Keep the specialised articles reachable, while the primary tree starts with tools.
    items=[]
    ordered=[f for _,_,files in SECTIONS for f in files]+['004.html','005.html','program.html']
    ordered+=sorted(f for f in titles if f not in ordered and f not in ['index.html','reference.html'] and not f.startswith('module-'))
    for f in dict.fromkeys(ordered):
        if f in titles:
            intro=DISPLAY[f]['intro'] if f in BY_FILE else (''.join(docs[f].xpath('//article/p[1]//text()'))[:170].rsplit(' ',1)[0]+'…' if len(''.join(docs[f].xpath('//article/p[1]//text()')))>170 else ''.join(docs[f].xpath('//article/p[1]//text()')))
            items.append((f,titles[f],intro))
    old=docs['reference.html'].xpath('//article')[0];old.getparent().replace(old,directory_article('Все инструкции','Выберите нужное действие. Для первого занятия откройте «Реклама в Seedance».',items))
    titles=all_titles(docs)
    index=[]
    for f,doc in docs.items():
        if not doc.xpath('//article'):continue # Legacy redirects retain their exact target.
        title=titles[f]
        doc.xpath('//title')[0].text=title+' · Молекула'
        for meta in doc.xpath('//meta[@name="description"]'):meta.set('content','Понятные инструкции Молекулы: действия в кабинете, полные запросы и примеры результатов.')
        old=doc.get_element_by_id('learning-menu');old.getparent().replace(old,nav(f,titles,models,roles))
        for label in doc.xpath('//span[contains(@class,"top-label")]'):label.text='База знаний'
        crumbs=doc.xpath('//div[contains(@class,"breadcrumbs")]')
        if crumbs:
            for el in crumbs[0].xpath('./span'):el.text='/ '+title
        for link in doc.xpath('//head/link[@rel="stylesheet"]'):
            if 'user-guide.css' not in link.get('href',''):link.set('href',link.get('href').split('?')[0]+'?v='+VERSION)
        for el in doc.xpath('//script[@src]'):el.set('src',el.get('src').split('?')[0]+'?v='+VERSION)
        existing=doc.xpath('//head/link[starts-with(@href,"user-guide.css")]')
        if not existing:doc.xpath('//head')[0].append(fragment('<link rel="stylesheet" href="user-guide.css?v='+VERSION+'">'))
        else:existing[0].set('href','user-guide.css?v='+VERSION)
        # Public archive files are retained; interactive progress IDs remain unchanged.
        (OUT/f).write_text('<!doctype html>\n'+LH.tostring(doc,encoding='unicode',method='html')+'\n')
        group=BY_FILE[f]['group'] if f in BY_FILE else 'Практика' if f.startswith('module-') else 'Инструкции'
        group={'seedance':'Курс Seedance','nachalo-raboty':'Начало работы','prompty-i-kontekst':'Запросы и контекст',
               'redaktura-poisk-i-perevod':'Работа с текстом','proekty-i-materialy':'Проекты и файлы',
               'tekst-i-yazykovye-modeli':'Текст','dokumenty-i-komanda':'Документы и работа',
               'teksty-i-publikatsii':'Тексты и публикации','izobrazheniya':'Изображения',
               'pravki-i-proverka-kachestva':'Правки изображений','kartochki-i-tovarnye-foto':'Карточки товара',
               'brend-portrety-i-skhemy':'Портреты и схемы','video':'Видео',
               'stsenarij-dvizhenie-i-semka':'Движение и сценарий','avatary':'Аватары',
               'audio':'Создать песню','muzyka-i-zvukovye-effekty':'Музыка',
               'golos-i-rasshifrovka':'Голосовой ввод','roli-dlya-biznesa':'Роли'}.get(group,group)
        article=doc.xpath('//article')[0]
        keywords=' '.join(article.itertext())[:12000]
        index.append(dict(title=title,type=group,href=f,keywords=keywords))
    for filename,data,kind in [('004.html',models,'Модель'),('005.html',roles,'Роль')]:
        for row in data:index.append(dict(title='Молли 1.0' if row['id']=='text-molecula' else row['name'],type=kind,href=filename+'#catalog-'+row['id'],keywords=row.get('task','')+' '+row.get('description','')))
    (OUT/'search-index.js').write_text('window.SEARCH_INDEX='+json.dumps(sorted(index,key=lambda r:r['href']),ensure_ascii=False)+';\n')
    js=re.sub(r"x\.title\+' '\+x\.type(?:\+' '\+\(x\.keywords\|\|''\))*", "x.title+' '+x.type+' '+(x.keywords||'')",(OUT/'revision.js').read_text())
    (OUT/'revision.js').write_text(js)
    (OUT/'user-guide.css').write_text('''/* User-guide teaching layout, layered over the established Molecula theme. */
.source-file{display:inline-flex;margin:5px 12px 5px 0}.source-file a.button{height:auto;white-space:normal}.module-screen video{max-height:68vh;width:100%;object-fit:contain;background:#151515}.module-screen audio{width:100%}.visual-sample img{display:block;max-width:100%;height:auto;margin:auto}.self-test{border:1px solid #d8cff8;border-radius:18px;padding:20px;margin:20px 0}.self-test summary{font-weight:600;cursor:pointer;color:#50259b}.human-guide .actions a:first-child{background:#6935e5;color:white}.human-guide .module-screen img{width:auto;max-width:100%;margin:auto;display:block}.human-guide .actions{display:flex;gap:12px;flex-wrap:wrap}.human-guide .actions a{white-space:normal;height:auto}.human-guide .lead{max-width:760px}.human-guide>p{max-width:780px}.human-example{margin:28px 0;border:1px solid var(--line,#e9e9ee);border-radius:20px;padding:24px;background:#fff}.human-example>summary{font-size:18px;font-weight:600;cursor:pointer}.human-example h3{font-size:16px;margin:24px 0 12px}.human-example pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f7f7fa;border-radius:14px;padding:20px;font-size:15px;line-height:1.65}.human-result{background:#f5f3ff;border-radius:16px;padding:4px 20px 12px;margin-top:20px}.human-result h3{color:#6236bd}.human-catalog>h2{font-size:20px}.human-catalog .human-example{padding:18px}.example-origin{font-size:14px;color:#777}.human-trouble{margin-top:30px}.human-guide .action-steps li{margin-bottom:12px}.module-screen video,.module-screen audio{max-width:100%;width:100%}.kb-tree-children>a{line-height:1.4}.kb-tree-branch summary{align-items:flex-start}.human-supplement{margin-top:36px}.human-example .copy-button{margin-top:8px}@media(max-width:680px){.human-example{padding:16px;border-radius:16px}.human-example pre{padding:14px;font-size:14px}.human-result{padding:4px 14px 10px}.human-example>summary{font-size:16px}.human-catalog .human-example{padding:12px}}
''')
    meta={g['file']:{'parent':g['group'],'mode':'image' if g['file'] in ['image-first.html','photo-styles.html','042.html','041.html','043.html','image-series.html'] else 'video' if g['file'] in ['video-first.html','051.html','video-templates.html'] else 'audio' if g['file']=='072.html' else 'text'} for g in GUIDES}
    for g in GUIDES:
        if 'mode' in g:meta[g['file']]['mode']=g['mode']
    meta['tools.html']={'parent':'nachalo-raboty','mode':'text'}
    meta['seedance.html']={'parent':None,'mode':'video'}
    (ROOT/'scripts/user-guide-routes.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    report={'guides':len(GUIDES),'role_profiles':len(roles),'model_profiles':len(models),'extended_specialised_articles':len(SUPPLEMENTS),'preserved_practical_tasks':27,'new_generations':0}
    (WORK/'build.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':main()
