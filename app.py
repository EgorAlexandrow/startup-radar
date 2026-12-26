import json
from pathlib import Path
import streamlit as st
from logic import load_programs, recommend_programs

st.set_page_config(page_title="Startup Radar", page_icon="✳", layout="wide", initial_sidebar_state="collapsed")
ROOT = Path(__file__).parent
USERS_PATH = ROOT / "data" / "users.json"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{--ink:#17231f;--muted:#69756f;--paper:#f6f7f3;--green:#245c49;--green2:#dcebe2;--lime:#c8e3a4;--line:#e4e9e3}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:var(--paper);color:var(--ink)}[data-testid="stHeader"]{background:transparent}
[data-testid="stToolbar"],footer{visibility:hidden}.block-container{max-width:1180px;padding-top:1.6rem;padding-bottom:4rem}
h1,h2,h3,h4{font-family:'Manrope',sans-serif!important;color:var(--ink);letter-spacing:-.04em}
h1{font-weight:800!important}p,li{color:var(--muted)}
.brand{display:flex;align-items:center;gap:10px;font-family:'Manrope',sans-serif;font-weight:800;letter-spacing:-.04em;color:var(--ink);font-size:1.12rem}
.brand-mark{width:32px;height:32px;border-radius:11px;background:var(--green);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:17px}
.nav-note{color:#718078;font-size:.86rem;padding-top:7px}.eyebrow{letter-spacing:.16em;font-size:.7rem;font-weight:700;color:var(--green);text-transform:uppercase}
.hero{background:#e9efe8;border:1px solid #dfe8df;border-radius:28px;padding:56px 58px;position:relative;overflow:hidden}
.hero h1{font-size:clamp(2.6rem,5vw,4.7rem);line-height:1.02;max-width:720px;margin:.65rem 0 1.1rem}
.hero-copy{max-width:590px;font-size:1.08rem;line-height:1.75;color:#5e6d64}
.hero-orb{position:absolute;width:310px;height:310px;border-radius:50%;right:5%;top:12%;background:var(--lime);opacity:.55}
.hero-orb:after{content:'';position:absolute;inset:38px;border:1px solid #8eae8d;border-radius:50%}
.hero-orb:before{content:'';position:absolute;width:110px;height:110px;left:100px;top:100px;border-radius:50%;background:#245c49;box-shadow:0 0 0 22px #245c4917,0 0 0 48px #245c490f}
.hero-chip{display:inline-block;padding:7px 12px;border:1px solid #cbd9ce;border-radius:30px;color:#426451;font-size:.76rem;font-weight:600;background:#ffffff59}
.section-kicker{color:var(--green);font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.15em}
.section-title{font-family:'Manrope',sans-serif;font-size:2rem;font-weight:800;letter-spacing:-.05em;color:var(--ink);margin:.35rem 0 .65rem}
.section-copy{color:var(--muted);line-height:1.7;max-width:650px}
.soft-card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:24px;height:100%}
.soft-card h3{font-size:1.12rem;margin:.5rem 0 .4rem}.card-icon{width:42px;height:42px;border-radius:14px;background:var(--green2);display:flex;align-items:center;justify-content:center;font-size:20px}
.step-no{font-family:'Manrope',sans-serif;color:#9eb8a4;font-weight:800;font-size:2rem}
.quote-panel{background:#1e4437;border-radius:24px;padding:34px;color:#fff}.quote-panel h2{color:#fff;font-size:2rem}.quote-panel p{color:#d1dfd5;line-height:1.75}
.footer-line{border-top:1px solid var(--line);padding-top:22px;color:#8a958e;font-size:.82rem}
.app-greeting{background:#e9efe8;border-radius:22px;padding:28px 30px;margin-bottom:22px}.app-greeting h1{font-size:2.1rem;margin:.35rem 0}
.stat-card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:19px 21px}.stat-label{color:#7a877f;font-size:.8rem}
.stat-value{color:var(--ink);font-family:'Manrope',sans-serif;font-size:1.8rem;font-weight:800;letter-spacing:-.05em}
.program-card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px;margin:12px 0}
.tag{display:inline-block;padding:5px 10px;background:#edf3ed;border-radius:30px;color:#426451;font-size:.72rem;font-weight:700;margin:0 5px 5px 0}
.muted-small{color:#87928b;font-size:.8rem}
div.stButton>button,div.stLinkButton>a,button[kind="primary"]{border-radius:999px!important;font-weight:700!important;min-height:44px!important}
div.stButton>button[kind="primary"],button[kind="primary"]{background:var(--green)!important;border-color:var(--green)!important;color:white!important}
div.stButton>button{border-color:#d6dfd7!important;color:var(--ink)!important;background:#fff!important}
div.stLinkButton>a{background:var(--green)!important;border:1px solid var(--green)!important;color:#fff!important}
[data-testid="stTextInput"] input{border-radius:12px}
[data-testid="stSidebar"]{background:#eef2ec}[data-testid="stSidebar"] .block-container{padding-top:2rem}
hr{border-color:var(--line)!important}
@media(max-width:800px){.hero{padding:34px 25px}.hero-orb{opacity:.18;right:-110px;top:30%}.block-container{padding-left:1rem;padding-right:1rem}}
</style>
""", unsafe_allow_html=True)

def brand():
    st.markdown('<div class="brand"><span class="brand-mark">✳</span> startup radar</div>', unsafe_allow_html=True)

def default_profile():
    return {"course":"1","stage":"идея","interests":["ИТ","ИИ"],"goal":"грант"}

def save_users(users):
    USERS_PATH.parent.mkdir(parents=True,exist_ok=True)
    USERS_PATH.write_text(json.dumps(users,ensure_ascii=False,indent=2),encoding="utf-8")

def load_users():
    USERS_PATH.parent.mkdir(parents=True,exist_ok=True)
    defaults={"demo":{"password":"demo123","profile":default_profile()}}
    if not USERS_PATH.exists():
        save_users(defaults)
        return defaults
    try:
        data=json.loads(USERS_PATH.read_text(encoding="utf-8"))
        if isinstance(data,dict):
            data.setdefault("demo",defaults["demo"])
            data["demo"]["password"]="demo123"
            data["demo"].setdefault("profile",default_profile())
            return data
    except (json.JSONDecodeError,OSError):
        pass
    save_users(defaults)
    return defaults

def init_state():
    st.session_state.setdefault("logged_in",False)
    st.session_state.setdefault("username",None)
    st.session_state.setdefault("profile",None)
    st.session_state.setdefault("page","home")
    st.session_state.setdefault("idea_notes","")

def go(page):
    st.session_state.page=page

init_state()
users=load_users()

def landing():
    brand()
    st.write("")
    st.markdown("""
    <div class="hero"><div class="hero-orb"></div><div style="position:relative;z-index:1">
    <span class="hero-chip">Платформа для тех, кто создаёт новое</span>
    <div class="eyebrow" style="margin-top:27px">От первой мысли — к первому клиенту</div>
    <h1>Идея заслуживает<br>шанса стать бизнесом.</h1>
    <div class="hero-copy">Startup Radar помогает начинающим предпринимателям пройти путь от идеи до первых продаж: найти возможности, проверить гипотезу, подготовить проект и встретить своих первых клиентов.</div>
    </div></div>""",unsafe_allow_html=True)
    st.write("")
    c1,c2=st.columns([1,1],gap="large")
    with c1:
        if st.button("Начать свой путь  →",type="primary",use_container_width=True):
            go("auth");st.rerun()
    with c2:
        st.markdown('<div class="nav-note">Одна платформа. Понятные следующие шаги. Поддержка на старте.</div>',unsafe_allow_html=True)
    st.write("")
    st.markdown('<div class="section-kicker">Кто мы</div><div class="section-title">Не просто каталог возможностей.</div><div class="section-copy">Мы — навигатор и практический помощник для людей, которые хотят превратить перспективную идею в жизнеспособный проект. Собираем полезные ресурсы в одном месте и помогаем понять, что делать дальше.</div>',unsafe_allow_html=True)
    st.write("")
    cols=st.columns(3,gap="medium")
    cards=[("◎","Находим возможности","Гранты, акселераторы, конкурсы, экспертные встречи и программы поддержки — с подбором под ваш проект."),("↗","Помогаем развиваться","Структурируем идею, определяем аудиторию, проверяем спрос и готовим основу для запуска продукта."),("＋","Приближаем первые продажи","Помогаем искать потенциальных клиентов, формулировать предложение и выстраивать первые контакты.")]
    for col,(icon,title,copy) in zip(cols,cards):
        with col: st.markdown(f'<div class="soft-card"><div class="card-icon">{icon}</div><h3>{title}</h3><p>{copy}</p></div>',unsafe_allow_html=True)
    st.write("")
    st.markdown('<div class="section-kicker">Наша миссия</div><div class="section-title">Сделать путь от идеи к делу понятнее.</div><div class="section-copy">На старте легко потеряться: непонятно, где искать поддержку, как проверить идею и кому предложить продукт. Мы соединяем информацию, инструменты и людей, чтобы у основателя появился ясный следующий шаг.</div>',unsafe_allow_html=True)
    st.write("")
    st.markdown('<div class="section-kicker">Как это работает</div><div class="section-title">Четыре этапа — один маршрут.</div>',unsafe_allow_html=True)
    steps=st.columns(4,gap="medium")
    step_data=[("01","Определяем точку старта","Идея, команда, стадия проекта и цели."),("02","Подбираем возможности","Программы, гранты и подходящие акселераторы."),("03","Развиваем проект","Аудитория, ценность, MVP и бизнес-модель."),("04","Ищем первых клиентов","Лиды, предложения, обратная связь и первые сделки.")]
    for col,(num,title,copy) in zip(steps,step_data):
        with col: st.markdown(f'<div class="soft-card"><div class="step-no">{num}</div><h3>{title}</h3><p>{copy}</p></div>',unsafe_allow_html=True)
    st.write("")
    a,b=st.columns([1.15,.85],gap="large")
    with a: st.markdown('<div class="section-kicker">Для кого</div><div class="section-title">Для тех, кто только начинает — и тех, кто уже пробует.</div><div class="section-copy">Студенты, исследователи, начинающие команды и независимые основатели. Не обязательно иметь готовый продукт: можно прийти с идеей, вопросом или желанием найти команду.</div>',unsafe_allow_html=True)
    with b: st.markdown('<div class="quote-panel"><div class="eyebrow" style="color:#c8e3a4">Наш принцип</div><h2>Меньше хаоса.<br>Больше движения.</h2><p>Не обещаем мгновенный успех. Помогаем разобраться в задаче, найти нужные ресурсы и сделать следующий проверяемый шаг.</p></div>',unsafe_allow_html=True)
    st.write("")
    st.markdown('<div class="section-kicker">Начните здесь</div><div class="section-title">Расскажите нам о своём проекте.</div><div class="section-copy">Создайте профиль, посмотрите подходящие программы и наметьте следующий шаг для своей идеи.</div>',unsafe_allow_html=True)
    if st.button("Перейти в Startup Radar  →",type="primary"):
        go("auth");st.rerun()
    st.write("")
    st.markdown('<div class="footer-line">✳ startup radar <span style="float:right">От идеи — к первым клиентам.</span></div>',unsafe_allow_html=True)

def auth_screen():
    brand();st.write("")
    if st.button("← На главную"): go("home");st.rerun()
    left,right=st.columns([1.05,.95],gap="large")
    with left:
        st.markdown('<div class="section-kicker">Личный кабинет</div><div class="section-title" style="font-size:2.5rem">Ваш следующий шаг начинается здесь.</div><div class="section-copy">Войдите, чтобы получить персональную подборку возможностей и продолжить работу над проектом.</div>',unsafe_allow_html=True)
        st.write("")
        st.markdown('<div class="soft-card"><div class="card-icon">✳</div><h3>Внутри платформы</h3><p>Персональные рекомендации · Каталог программ · Профиль проекта · Рабочие заметки</p></div>',unsafe_allow_html=True)
    with right:
        st.subheader("С возвращением")
        st.caption("Войдите в аккаунт или создайте новый профиль.")
        with st.form("auth_form"):
            login=st.text_input("Логин",placeholder="Введите логин")
            password=st.text_input("Пароль",type="password",placeholder="Введите пароль")
            x,y=st.columns(2)
            with x: sign_in=st.form_submit_button("Войти",type="primary",use_container_width=True)
            with y: register=st.form_submit_button("Регистрация",use_container_width=True)
        if sign_in:
            if login in users and users[login].get("password")==password:
                st.session_state.logged_in=True;st.session_state.username=login
                st.session_state.profile=users[login].get("profile",default_profile());go("dashboard");st.rerun()
            else: st.error("Не удалось войти. Проверьте логин и пароль.")
        if register:
            clean_login,clean_password=login.strip(),password.strip()
            if len(clean_login)<3 or len(clean_password)<4: st.warning("Логин — от 3 символов, пароль — от 4 символов.")
            elif clean_login in users: st.error("Такой логин уже существует.")
            else:
                profile=default_profile();users[clean_login]={"password":clean_password,"profile":profile};save_users(users)
                st.session_state.logged_in=True;st.session_state.username=clean_login;st.session_state.profile=profile;go("dashboard");st.rerun()
        st.caption("Демо-доступ: логин demo, пароль demo123.")

def app_header():
    c1,c2,c3=st.columns([2,1.2,.8])
    with c1: brand()
    with c2: st.markdown(f'<div class="nav-note">Рабочее пространство · {st.session_state.username}</div>',unsafe_allow_html=True)
    with c3:
        if st.button("Выйти",use_container_width=True):
            st.session_state.logged_in=False;st.session_state.username=None;st.session_state.profile=None;go("home");st.rerun()
    st.markdown("---")

def sidebar_navigation():
    with st.sidebar:
        brand();st.write("");st.caption("РАБОЧЕЕ ПРОСТРАНСТВО")
        for label,key in [("Обзор","dashboard"),("Возможности","opportunities"),("Развитие идеи","development"),("Мой профиль","profile")]:
            if st.button(label,key=f"nav_{key}",use_container_width=True,type="primary" if st.session_state.page==key else "secondary"):
                go(key);st.rerun()
        st.markdown("---");st.caption("Ваш проект растёт шаг за шагом.")

def profile_editor(profile):
    courses=["1","2","3","4","5","6"];stages=["нет проекта","идея","MVP","продукт"]
    interests_all=["ИТ","ИИ","робототехника","биотех","финтех","соцпроекты"];goals=["грант","акселератор","мероприятие","нетворкинг"]
    with st.form("profile_form"):
        course=st.selectbox("Курс",courses,index=courses.index(profile.get("course","1")))
        stage=st.selectbox("Стадия проекта",stages,index=stages.index(profile.get("stage","идея")))
        interests=st.multiselect("Интересы и направления",interests_all,default=[x for x in profile.get("interests",[]) if x in interests_all])
        goal=st.selectbox("Главная цель",goals,index=goals.index(profile.get("goal","грант")))
        submitted=st.form_submit_button("Сохранить профиль",type="primary")
    if submitted:
        updated={"course":course,"stage":stage,"interests":interests,"goal":goal}
        st.session_state.profile=updated;users[st.session_state.username]["profile"]=updated;save_users(users)
        st.success("Профиль обновлён.");st.rerun()

def dashboard():
    profile=st.session_state.profile or default_profile();results=recommend_programs(profile,load_programs())
    st.markdown(f'<div class="app-greeting"><div class="eyebrow">Ваш Startup Radar</div><h1>Добро пожаловать, {st.session_state.username}.</h1><div class="section-copy">Сегодня хороший день, чтобы сделать ещё один шаг к запуску проекта.</div></div>',unsafe_allow_html=True)
    a,b,c=st.columns(3)
    for col,label,value in [(a,"Подходящих программ",len(results)),(b,"Стадия проекта",profile["stage"].upper()),(c,"Ваш курс",f'{profile["course"]} курс')]:
        with col: st.markdown(f'<div class="stat-card"><div class="stat-label">{label}</div><div class="stat-value">{value}</div></div>',unsafe_allow_html=True)
    st.write("");st.markdown('<div class="section-kicker">Подборка для вас</div><div class="section-title">Возможности, с которых стоит начать.</div>',unsafe_allow_html=True)
    if not results: st.info("Пока нет подходящих программ. Обновите профиль, чтобы расширить подборку.")
    for item in results[:3]:
        p=item["program"]
        st.markdown(f'<div class="program-card"><span class="tag">{p["type"]}</span><span class="tag">{p["format"]}</span><h3>{p["title"]}</h3><p>{p["description"]}</p><div class="muted-small">Подходит вам · {item["score"]} баллов · Дедлайн: {p["deadline"]}</div></div>',unsafe_allow_html=True)
        st.link_button("Подробнее о программе ↗",p["link"])
    st.write("");st.markdown('<div class="section-kicker">Следующий шаг</div><div class="section-title">Что будем развивать сегодня?</div>',unsafe_allow_html=True)
    x,y=st.columns(2)
    with x:
        if st.button("Посмотреть все возможности →",use_container_width=True): go("opportunities");st.rerun()
    with y:
        if st.button("Поработать над идеей →",use_container_width=True): go("development");st.rerun()

def opportunities():
    profile=st.session_state.profile or default_profile()
    st.markdown('<div class="section-kicker">Каталог</div><div class="section-title">Возможности для вашего проекта.</div><div class="section-copy">Подборка учитывает курс, стадию проекта, интересы и цель. Вы можете изменить параметры в профиле.</div>',unsafe_allow_html=True)
    results=recommend_programs(profile,load_programs())
    if not results: st.info("Подходящих программ пока нет. Попробуйте изменить профиль.")
    for item in results:
        p=item["program"]
        st.markdown(f'<div class="program-card"><span class="tag">{p["type"]}</span><span class="tag">{p["format"]}</span><h3>{p["title"]}</h3><p>{p["description"]}</p><div class="muted-small">Дедлайн: {p["deadline"]} · Релевантность: {item["score"]} баллов</div></div>',unsafe_allow_html=True)
        with st.expander("Почему программа подходит"):
            for reason in item["explanation"]: st.write("• "+reason)
        st.link_button("Перейти к организатору ↗",p["link"])

def development():
    st.markdown('<div class="section-kicker">Работа над проектом</div><div class="section-title">Превратите идею в понятный план.</div><div class="section-copy">Пока это лёгкое рабочее пространство: зафиксируйте замысел и ключевые вопросы, к которым можно вернуться.</div>',unsafe_allow_html=True)
    st.write("")
    with st.form("idea_form"):
        idea=st.text_area("Опишите свою идею",value=st.session_state.idea_notes,placeholder="Какую проблему вы хотите решить? Для кого? Как люди справляются с ней сейчас?",height=180)
        audience=st.text_input("Кто может стать вашим первым клиентом?",placeholder="Например: небольшие онлайн-школы, лаборатории, локальный бизнес")
        problem=st.text_input("Какую проблему вы решаете?",placeholder="Коротко сформулируйте главную боль клиента")
        save=st.form_submit_button("Сохранить заметки",type="primary")
    if save:
        st.session_state.idea_notes=idea;st.session_state.idea_audience=audience;st.session_state.idea_problem=problem
        st.success("Заметки сохранены в текущей сессии.")
    st.write("")
    st.markdown('<div class="soft-card"><div class="section-kicker">Подсказка</div><h3>Начните не с продукта, а с проблемы.</h3><p>Поговорите с 5–10 потенциальными пользователями. Узнайте, как они решают задачу сейчас, что им неудобно и готовы ли они попробовать альтернативу. Это поможет проверить спрос до больших затрат на разработку.</p></div>',unsafe_allow_html=True)

def profile_page():
    st.markdown('<div class="section-kicker">Настройки</div><div class="section-title">Профиль основателя.</div><div class="section-copy">Расскажите немного о себе и проекте — так рекомендации будут точнее.</div>',unsafe_allow_html=True)
    st.write("");profile_editor(st.session_state.profile or default_profile())

if not st.session_state.logged_in:
    auth_screen() if st.session_state.page=="auth" else landing()
else:
    sidebar_navigation();app_header()
    page=st.session_state.page
    if page not in {"dashboard","opportunities","development","profile"}: page="dashboard"
    {"dashboard":dashboard,"opportunities":opportunities,"development":development,"profile":profile_page}[page]()
