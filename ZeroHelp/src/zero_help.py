import json, os, shutil, subprocess, sys
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

APP_NAME = "ZERO HELP"
ROOT = Path(os.getenv("APPDATA", Path.home())) / "ZeroHelp"
DATA = ROOT / "data.json"
BACKUPS = ROOT / "backups"
ROOT.mkdir(parents=True, exist_ok=True)
BACKUPS.mkdir(parents=True, exist_ok=True)

DEFAULT_PACKS = [
    {"id":"pause-minimal","name":"Минималистичная пауза","category":"Пауза","description":"Компактная структура меню паузы с упором на читаемость.","components":["Заголовок","Список действий","Подсказки клавиш"],"favorite":False},
    {"id":"pause-dark","name":"Тёмная пауза","category":"Пауза","description":"Тёмная карточная компоновка меню и быстрых действий.","components":["Фон","Карточки","Кнопки","Подсказки"],"favorite":False},
    {"id":"casino-classic","name":"Классическое казино","category":"Казино","description":"Макет информационных блоков и навигации для игрового интерфейса.","components":["Баланс","Информация","Навигация","Статус"],"favorite":False},
    {"id":"dealer-clean","name":"Автосалон Clean","category":"Автосалоны","description":"Чистая карточная сетка для списка транспорта и характеристик.","components":["Карточки транспорта","Характеристики","Фильтры"],"favorite":False},
    {"id":"vehicle-round","name":"Круговой спидометр","category":"Транспорт","description":"Визуальная концепция круглого индикатора скорости.","components":["Скорость","Топливо","Передача"],"favorite":False},
    {"id":"vehicle-classic","name":"Классическая панель","category":"Транспорт","description":"Компактная панель показателей транспорта.","components":["Скорость","Состояние","Топливо"],"favorite":False},
    {"id":"hud-compact","name":"Компактный HUD","category":"HUD","description":"Упорядоченная компоновка небольших информационных блоков.","components":["Мини-карта","Статус","Уведомления"],"favorite":False},
    {"id":"hud-paper","name":"Paper UI","category":"HUD","description":"Светлая контрастная концепция интерфейсных карточек.","components":["Карточки","Текст","Индикаторы"],"favorite":False}
]

DEFAULT = {
    "game_path":"",
    "profiles":[],
    "active_profile":0,
    "packs":DEFAULT_PACKS,
    "compositions":[],
    "database":[],
    "hud_projects":[],
    "interface":{
        "crosshair":{"enabled":False,"style":"Точка","size":6,"color":"#ff3434"},
        "damage_marker":{"enabled":False,"style":"Классический","duration":0.5},
        "vehicle":{"preset":"Стандартный"},
        "graphics":{"preset":"По умолчанию","gamma":1.0,"saturation":1.0,"fog":"Игра управляет"},
        "utilities":{"notes":""}
    },
    "preferences":{"theme":"Красно-чёрная","launch_on_start":False}
}

def merge_defaults(old):
    d = DEFAULT.copy()
    d = json.loads(json.dumps(DEFAULT, ensure_ascii=False))
    if not isinstance(old, dict): return d
    for k,v in old.items():
        if k not in ("profiles","packs","compositions","database","preferences"):
            d[k] = v
    d["profiles"] = old.get("profiles", [])
    if not d["profiles"] and isinstance(old.get("profile"), dict):
        p = old["profile"]
        d["profiles"] = [{
            "name":"Мой профиль",
            "character":p.get("character",""),
            "server":"",
            "faction":p.get("faction",""),
            "side":"",
            "rank":p.get("rank",""),
            "keyboard":p.get("keyboard","Русская"),
            "quick_menu":p.get("quick_menu","Круговое"),
            "notes":""
        }]
    d["packs"] = old.get("packs") or d["packs"]
    d["compositions"] = old.get("compositions", [])
    d["database"] = old.get("database", [])
    d["hud_projects"] = old.get("hud_projects", [])
    d["interface"] = {**d.get("interface", {}), **old.get("interface", {})}
    d["preferences"] = {**d["preferences"], **old.get("preferences", {})}
    d["active_profile"] = min(max(int(old.get("active_profile",0) or 0),0), max(0,len(d["profiles"])-1))
    return d

def load_data():
    if DATA.exists():
        try: return merge_defaults(json.loads(DATA.read_text(encoding="utf-8")))
        except Exception: pass
    return json.loads(json.dumps(DEFAULT, ensure_ascii=False))

data = load_data()

def save_data():
    ROOT.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def backup_data():
    if DATA.exists():
        target = BACKUPS / f"zerohelp-{datetime.now():%Y%m%d-%H%M%S}.json"
        shutil.copy2(DATA, target)
        return target
    save_data()
    return None

class ZeroHelp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ZERO HELP — Hassle 2.0")
        self.geometry("1240x800")
        self.minsize(1000,680)
        self.configure(bg="#101014")
        self.red="#ed3038"; self.panel="#17171d"; self.card_color="#222229"
        self.fg="#f4f4f5"; self.muted="#a3a3ad"; self.line="#34343d"
        self.style=ttk.Style(self); self.style.theme_use("clam")
        self.style.configure("TCombobox",fieldbackground=self.card_color,background=self.card_color,foreground=self.fg)
        self.style.configure("TEntry",fieldbackground=self.card_color,foreground=self.fg)
        self.style.configure("Treeview",background=self.card_color,fieldbackground=self.card_color,foreground=self.fg,rowheight=28)
        self.style.configure("Treeview.Heading",background="#303038",foreground=self.fg)
        self.current="Главная"
        self.build_shell(); self.show_page("Главная")

    def build_shell(self):
        self.configure(bg="#0d0e12")
        top = tk.Frame(self, bg="#111319", height=76)
        top.pack(fill="x")
        top.pack_propagate(False)
        brand = tk.Frame(top, bg="#111319")
        brand.pack(side="left", padx=25)
        tk.Label(brand, text="ZERO", fg=self.red, bg="#111319",
                 font=("Segoe UI", 23, "bold")).pack(side="left")
        tk.Label(brand, text="HELP", fg="#f4f4f5", bg="#111319",
                 font=("Segoe UI", 23, "bold")).pack(side="left", padx=(4, 0))
        tk.Label(brand, text="  /  GAME CENTER", fg="#858995", bg="#111319",
                 font=("Segoe UI", 8, "bold")).pack(side="left", padx=(13, 0), pady=(12, 0))
        status = tk.Frame(top, bg="#111319")
        status.pack(side="right", padx=25)
        tk.Label(status, text="●", fg="#55c98b", bg="#111319",
                 font=("Segoe UI", 10)).pack(side="left", padx=(0, 7))
        tk.Label(status, text="ЛОКАЛЬНЫЙ РЕЖИМ", fg="#a7abb5", bg="#111319",
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        body = tk.Frame(self, bg="#0d0e12")
        body.pack(fill="both", expand=True)
        self.nav = tk.Frame(body, bg="#13151b", width=246)
        self.nav.pack(side="left", fill="y")
        self.nav.pack_propagate(False)
        tk.Label(self.nav, text="НАВИГАЦИЯ", bg="#13151b", fg="#737986",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=22, pady=(25, 10))
        self.nav_buttons = {}
        groups = [
            ("РАБОЧЕЕ ПРОСТРАНСТВО", ["Главная", "Профили"]),
            ("БИБЛИОТЕКА", ["Каталог сборок", "Конструктор"]),
            ("ИНСТРУМЕНТЫ", ["Редактор интерфейсов", "База знаний"]),
            ("ПРИЛОЖЕНИЕ", ["Настройки"])
        ]
        for caption, names in groups:
            tk.Label(self.nav, text=caption, bg="#13151b", fg="#626875",
                     font=("Segoe UI", 7, "bold")).pack(anchor="w", padx=22, pady=(17, 6))
            for name in names:
                b = tk.Button(self.nav, text="   " + name, anchor="w", relief="flat", bd=0,
                    bg="#13151b", fg="#c7cad1", activebackground="#29212a",
                    activeforeground="#ffffff", font=("Segoe UI", 10),
                    padx=12, pady=12, cursor="hand2",
                    command=lambda n=name: self.show_page(n))
                b.pack(fill="x", padx=10, pady=2)
                self.nav_buttons[name] = b
        foot = tk.Frame(self.nav, bg="#13151b")
        foot.pack(side="bottom", fill="x", padx=20, pady=18)
        tk.Frame(foot, bg="#292c35", height=1).pack(fill="x", pady=(0, 12))
        tk.Label(foot, text="ZERO HELP  •  RED EDITION", bg="#13151b",
                 fg="#858995", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(foot, text="Все настройки хранятся на устройстве", bg="#13151b",
                 fg="#626875", font=("Segoe UI", 7)).pack(anchor="w", pady=(4, 0))
        area = tk.Frame(body, bg="#0d0e12")
        area.pack(side="left", fill="both", expand=True)
        self.pagebar = tk.Frame(area, bg="#111319", height=48)
        self.pagebar.pack(fill="x")
        self.pagebar.pack_propagate(False)
        self.page_title = tk.Label(self.pagebar, text="ГЛАВНАЯ", bg="#111319",
                                   fg="#e7e9ee", font=("Segoe UI", 9, "bold"))
        self.page_title.pack(side="left", padx=28, pady=14)
        tk.Label(self.pagebar, text="HASSLE 2.0", bg="#111319", fg="#777d89",
                 font=("Segoe UI", 8, "bold")).pack(side="right", padx=28)
        self.content = tk.Frame(area, bg="#0d0e12")
        self.content.pack(side="left", fill="both", expand=True, padx=30, pady=26)
    def clear(self):
        for w in self.content.winfo_children(): w.destroy()

    def heading(self,title,subtitle=""):
        tk.Label(self.content,text=title,bg="#101014",fg=self.fg,font=("Segoe UI",24,"bold")).pack(anchor="w")
        if subtitle: tk.Label(self.content,text=subtitle,bg="#101014",fg=self.muted,font=("Segoe UI",10),wraplength=900,justify="left").pack(anchor="w",pady=(5,18))

    def card(self,parent,title,description=None):
        outer = tk.Frame(parent, bg="#0d0e12")
        outer.pack(fill="x", pady=7)
        f = tk.Frame(outer, bg="#191c24", highlightthickness=1, highlightbackground="#2b303b")
        f.pack(fill="x")
        tk.Frame(f, bg=self.red, width=3).pack(side="left", fill="y")
        inner = tk.Frame(f, bg="#191c24")
        inner.pack(side="left", fill="both", expand=True)
        tk.Label(inner, text=title, bg="#191c24", fg="#f1f2f5",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(13, 4))
        if description:
            tk.Label(inner, text=description, bg="#191c24", fg="#9da3af",
                     font=("Segoe UI", 9), wraplength=900, justify="left").pack(
                         anchor="w", padx=16, pady=(0, 13))
        return inner
    def button(self,parent,text,command,primary=False):
        return tk.Button(parent,text=text,command=command,bg=self.red if primary else "#34343d",fg="white",
            activebackground="#ff5158",activeforeground="white",relief="flat",bd=0,padx=15,pady=9,
            font=("Segoe UI",9,"bold"),cursor="hand2")

    def field(self,parent,label,value,on_change,choices=None,width=34):
        row=tk.Frame(parent,bg=self.card_color); row.pack(fill="x",padx=16,pady=6)
        tk.Label(row,text=label,bg=self.card_color,fg=self.muted,width=23,anchor="w").pack(side="left")
        var=tk.StringVar(value=str(value))
        if choices: w=ttk.Combobox(row,textvariable=var,values=choices,state="readonly",width=width)
        else: w=tk.Entry(row,textvariable=var,bg="#17171c",fg=self.fg,insertbackground="white",relief="flat",width=width)
        w.pack(side="left",ipady=5); var.trace_add("write",lambda *_:on_change(var.get()))
        return var

    def active_profile(self):
        if not data["profiles"]: return None
        return data["profiles"][data["active_profile"]]

    def show_page(self,name):
        self.current=name; self.clear()
        if hasattr(self, "page_title"): self.page_title.configure(text=name.upper())
        for n,b in self.nav_buttons.items():
            b.configure(bg="#302024" if n==name else "#15151a")
        {"Главная":self.page_home,"Профили":self.page_profiles,"Каталог сборок":self.page_packs,
         "Конструктор":self.page_builder,"Редактор интерфейсов":self.page_editor,"База знаний":self.page_database,"Настройки":self.page_settings}[name]()

    def page_home(self):
        p = self.active_profile()
        self.heading("Панель управления", "Добро пожаловать в ZERO HELP. Управляйте профилями, проектами и пользовательскими интерфейсами из одного места.")
        hero = tk.Frame(self.content, bg="#1b1d27", highlightthickness=1, highlightbackground="#34313d")
        hero.pack(fill="x", pady=(0, 18))
        hero_left = tk.Frame(hero, bg="#1b1d27")
        hero_left.pack(side="left", fill="both", expand=True, padx=22, pady=20)
        tk.Label(hero_left, text="ZERO HELP  /  RED EDITION", bg="#1b1d27", fg=self.red,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(hero_left, text="ТВОЁ ИГРОВОЕ\nПРОСТРАНСТВО", bg="#1b1d27", fg="#f5f5f7",
                 font=("Segoe UI", 22, "bold"), justify="left").pack(anchor="w", pady=(8, 5))
        tk.Label(hero_left, text="Профили, HUD-макеты и наборы интерфейсов — в одном приложении.",
                 bg="#1b1d27", fg="#a6aab4", font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 14))
        self.button(hero_left, "ОТКРЫТЬ КАТАЛОГ", lambda: self.show_page("Каталог сборок"), True).pack(anchor="w")
        badge = tk.Frame(hero, bg="#242631", width=170, height=150)
        badge.pack(side="right", padx=22, pady=18)
        badge.pack_propagate(False)
        tk.Label(badge, text="ZH", bg="#242631", fg=self.red,
                 font=("Segoe UI", 42, "bold")).place(relx=.5, rely=.43, anchor="center")
        tk.Label(badge, text="LOCAL EDITION", bg="#242631", fg="#858b98",
                 font=("Segoe UI", 7, "bold")).place(relx=.5, rely=.78, anchor="center")
        tiles = tk.Frame(self.content, bg="#0d0e12")
        tiles.pack(fill="x", pady=(0, 12))
        stats = [
            ("ПРОФИЛИ", str(len(data["profiles"])), "Сохранённые игровые профили"),
            ("СБОРКИ", str(len(data["packs"])), "Наборы и концепции интерфейса"),
            ("HUD-ПРОЕКТЫ", str(len(data.get("hud_projects", []))), "Твои макеты редактора")
        ]
        for title, value, hint in stats:
            tile = tk.Frame(tiles, bg="#191c24", highlightthickness=1, highlightbackground="#2b303b")
            tile.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Label(tile, text=title, bg="#191c24", fg="#858b98",
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=15, pady=(13, 4))
            tk.Label(tile, text=value, bg="#191c24", fg="#f4f5f7",
                     font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=15)
            tk.Label(tile, text=hint, bg="#191c24", fg="#858b98",
                     font=("Segoe UI", 8)).pack(anchor="w", padx=15, pady=(0, 13))
        columns = tk.Frame(self.content, bg="#0d0e12")
        columns.pack(fill="x", pady=(4, 0))
        left = tk.Frame(columns, bg="#0d0e12")
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = tk.Frame(columns, bg="#0d0e12")
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        profile_text = (p.get("name", "Без имени") + "  •  " + (p.get("character") or "Персонаж не указан")) if p else "Профиль ещё не создан"
        pf = self.card(left, "АКТИВНЫЙ ПРОФИЛЬ", profile_text)
        self.button(pf, "ПРОФИЛИ", lambda: self.show_page("Профили"), True).pack(anchor="w", padx=16, pady=(0, 13))
        game_text = data.get("game_path") or "Путь к исполняемому файлу не выбран"
        gf = self.card(right, "ЗАПУСК ИГРЫ", game_text)
        actions = tk.Frame(gf, bg="#191c24")
        actions.pack(anchor="w", padx=16, pady=(0, 13))
        self.button(actions, "ВЫБРАТЬ EXE", self.pick_game).pack(side="left", padx=(0, 7))
        self.button(actions, "ЗАПУСТИТЬ", self.launch_game, True).pack(side="left")
        tools = self.card(self.content, "БЫСТРЫЙ ДОСТУП", "Продолжить работу над интерфейсом или создать резервную копию данных.")
        actions = tk.Frame(tools, bg="#191c24")
        actions.pack(anchor="w", padx=16, pady=(0, 13))
        self.button(actions, "РЕДАКТОР HUD", lambda: self.show_page("Редактор интерфейсов")).pack(side="left", padx=(0, 7))
        self.button(actions, "КОНСТРУКТОР", lambda: self.show_page("Конструктор")).pack(side="left", padx=(0, 7))
        self.button(actions, "РЕЗЕРВНАЯ КОПИЯ", self.do_backup).pack(side="left")
    def pick_game(self):
        p=filedialog.askopenfilename(title="Выберите исполняемый файл игры",filetypes=[("Программы","*.exe"),("Все файлы","*.*")])
        if p: data["game_path"]=p; save_data(); self.show_page("Главная")

    def launch_game(self):
        p=data.get("game_path","")
        if not p or not Path(p).exists():
            messagebox.showwarning(APP_NAME,"Сначала укажите путь к EXE игры."); return
        try: os.startfile(p)
        except Exception as e: messagebox.showerror("Ошибка запуска",str(e))

    def page_profiles(self):
        self.heading("Игровые профили","Создавайте отдельные локальные профили персонажей и переключайтесь между ними.")
        row=tk.Frame(self.content,bg="#101014"); row.pack(fill="x",pady=(0,10))
        self.button(row,"＋ Новый профиль",self.profile_wizard,True).pack(side="left",padx=(0,8))
        self.button(row,"Экспорт активного",self.export_profile).pack(side="left",padx=(0,8))
        self.button(row,"Импорт профиля",self.import_profile).pack(side="left")
        if not data["profiles"]:
            self.card(self.content,"Пока нет профилей","Нажмите «Новый профиль», чтобы пройти мастер настройки."); return
        for i,p in enumerate(data["profiles"]):
            f=self.card(self.content,p.get("name","Профиль"),f"{p.get('character','')}  •  {p.get('server','')}  •  {p.get('faction','')}  •  {p.get('rank','')}")
            r=tk.Frame(f,bg=self.card_color); r.pack(anchor="w",padx=16,pady=(0,12))
            self.button(r,"Активировать",lambda n=i:self.activate_profile(n),i==data["active_profile"]).pack(side="left",padx=(0,6))
            self.button(r,"Изменить",lambda x=p:self.edit_profile(x)).pack(side="left",padx=6)
            self.button(r,"Удалить",lambda x=p:self.delete_profile(x)).pack(side="left",padx=6)

    def profile_wizard(self):
        p={"name":"Новый профиль","character":"","server":"","faction":"Не выбрана","side":"Не указана","rank":"",
           "keyboard":"Русская","quick_menu":"Круговое","notes":""}
        self.profile_form(p,new=True)

    def edit_profile(self,p): self.profile_form(p,new=False)

    def profile_form(self,p,new=False):
        win=tk.Toplevel(self); win.title("Мастер игрового профиля"); win.geometry("620x690"); win.configure(bg="#101014"); win.transient(self); win.grab_set()
        tk.Label(win,text="НАСТРОЙКА ПРОФИЛЯ",bg="#101014",fg=self.fg,font=("Segoe UI",19,"bold")).pack(anchor="w",padx=24,pady=(22,4))
        tk.Label(win,text="Заполните основные данные. Их можно изменить в любое время.",bg="#101014",fg=self.muted,font=("Segoe UI",9)).pack(anchor="w",padx=24,pady=(0,14))
        body=tk.Frame(win,bg=self.card_color); body.pack(fill="both",expand=True,padx=20,pady=8)
        vars={}
        fields=[
            ("Название профиля","name",None),("Имя персонажа","character",None),("Сервер","server",None),
            ("Фракция","faction",["Не выбрана","МВД","ФСБ","ФСИН","МО","МЧС","МЗ","Правительство","ТРК"]),
            ("Сторона / подразделение","side",None),("Звание","rank",None),
            ("Раскладка клавиатуры","keyboard",["Русская","Английская"]),
            ("Быстрое меню","quick_menu",["Круговое","Блок-меню"])
        ]
        for label,key,choices in fields:
            vars[key]=self.field(body,label,p.get(key,""),lambda v,k=key:p.__setitem__(k,v),choices)
        tk.Label(body,text="Заметки",bg=self.card_color,fg=self.muted).pack(anchor="w",padx=16,pady=(10,3))
        notes=tk.Text(body,height=4,bg="#17171c",fg=self.fg,insertbackground="white",relief="flat")
        notes.pack(fill="x",padx=16,pady=(0,12)); notes.insert("1.0",p.get("notes",""))
        def save():
            p["notes"]=notes.get("1.0","end").strip()
            if not p.get("name","").strip(): messagebox.showwarning("Профиль","Укажите название профиля.",parent=win); return
            if new: data["profiles"].append(p); data["active_profile"]=len(data["profiles"])-1
            save_data(); win.destroy(); self.show_page("Профили")
        self.button(win,"Сохранить профиль",save,True).pack(anchor="e",padx=24,pady=16)

    def activate_profile(self,i):
        data["active_profile"]=i; save_data(); self.show_page("Профили")

    def delete_profile(self,p):
        if messagebox.askyesno("Удалить профиль",f"Удалить «{p.get('name')}»?"):
            idx=data["profiles"].index(p); data["profiles"].remove(p)
            data["active_profile"]=min(data["active_profile"],max(0,len(data["profiles"])-1))
            save_data(); self.show_page("Профили")

    def export_profile(self):
        p=self.active_profile()
        if not p: messagebox.showinfo(APP_NAME,"Нет активного профиля."); return
        path=filedialog.asksaveasfilename(defaultextension=".json",initialfile="zerohelp-profile.json",filetypes=[("JSON","*.json")])
        if path: Path(path).write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding="utf-8")

    def import_profile(self):
        path=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if not path:return
        try:
            p=json.loads(Path(path).read_text(encoding="utf-8"))
            if not isinstance(p,dict) or not p.get("name"): raise ValueError("Файл не похож на профиль ZERO HELP.")
            data["profiles"].append(p); data["active_profile"]=len(data["profiles"])-1; save_data(); self.show_page("Профили")
        except Exception as e: messagebox.showerror("Импорт",str(e))

    def page_packs(self):
        self.heading("Каталог сборок","Библиотека интерфейсных концепций. Карточки описывают макеты и не устанавливают модификации в игру.")
        bar=tk.Frame(self.content,bg="#101014"); bar.pack(fill="x",pady=(0,10))
        search=tk.StringVar(); category=tk.StringVar(value="Все категории")
        ent=tk.Entry(bar,textvariable=search,bg="#202027",fg=self.fg,insertbackground="white",relief="flat",width=38)
        ent.pack(side="left",ipady=8,padx=(0,8))
        combo=ttk.Combobox(bar,textvariable=category,state="readonly",values=["Все категории","Пауза","Казино","Автосалоны","Транспорт","HUD"],width=18)
        combo.pack(side="left",ipady=5,padx=(0,8))
        self.button(bar,"＋ Импорт сборки",self.import_pack).pack(side="right")
        listing=tk.Frame(self.content,bg="#101014"); listing.pack(fill="both",expand=True)
        def render(*_):
            for w in listing.winfo_children(): w.destroy()
            q=search.get().lower().strip(); cat=category.get()
            matches=[x for x in data["packs"] if (cat=="Все категории" or x.get("category")==cat) and (q in (x.get("name","")+x.get("description","")+x.get("category","")).lower())]
            if not matches:
                tk.Label(listing,text="Ничего не найдено.",bg="#101014",fg=self.muted).pack(anchor="w",pady=15); return
            for pack in matches:
                f=self.card(listing,pack.get("name","Сборка"),f"{pack.get('category','')}  •  {pack.get('description','')}")
                row=tk.Frame(f,bg=self.card_color); row.pack(fill="x",padx=16,pady=(0,12))
                tk.Label(row,text="Элементы: "+", ".join(pack.get("components",[])),bg=self.card_color,fg=self.muted,wraplength=620,justify="left").pack(side="left",fill="x",expand=True)
                self.button(row,"★" if pack.get("favorite") else "☆",lambda x=pack:self.toggle_favorite(x)).pack(side="right",padx=3)
                self.button(row,"В конструктор",lambda x=pack:self.add_pack_to_builder(x),True).pack(side="right",padx=3)
                self.button(row,"Подробнее",lambda x=pack:self.pack_details(x)).pack(side="right",padx=3)
        search.trace_add("write",render); category.trace_add("write",render); render()

    def pack_details(self,p):
        messagebox.showinfo(p.get("name","Сборка"),p.get("description","")+"\n\nКатегория: "+p.get("category","")+"\nЭлементы: "+", ".join(p.get("components",[]))+"\n\nЭто описание макета, не готовый игровой мод.")

    def toggle_favorite(self,p):
        p["favorite"]=not p.get("favorite",False); save_data(); self.show_page("Каталог сборок")

    def add_pack_to_builder(self,p):
        self.builder_selection=getattr(self,"builder_selection",[])
        if p["id"] not in self.builder_selection:self.builder_selection.append(p["id"])
        self.show_page("Конструктор")

    def import_pack(self):
        path=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if not path:return
        try:
            p=json.loads(Path(path).read_text(encoding="utf-8"))
            if not isinstance(p,dict) or not p.get("name") or not p.get("category"): raise ValueError("Нужны поля name и category.")
            p.setdefault("id","custom-"+str(int(datetime.now().timestamp()))); p.setdefault("description","Импортированная пользовательская сборка.")
            p.setdefault("components",[]); p.setdefault("favorite",False)
            data["packs"].append(p); save_data(); self.show_page("Каталог сборок")
        except Exception as e: messagebox.showerror("Импорт сборки",str(e))

    def page_builder(self):
        self.heading("Конструктор","Собирайте собственную композицию из элементов каталога и сохраняйте её как отдельный проект.")
        selected=getattr(self,"builder_selection",[])
        if not selected:selected=[x["id"] for x in data["packs"][:2]]
        self.builder_selection=selected
        name=tk.StringVar(value="Моя композиция")
        f=self.card(self.content,"Новая композиция","Выберите наборы, которые хотите объединить в одной концепции.")
        self.field(f,"Название",name.get(),lambda v:name.set(v))
        listbox=tk.Listbox(f,selectmode="multiple",bg="#17171c",fg=self.fg,selectbackground="#7f252c",height=12,relief="flat",font=("Segoe UI",10))
        listbox.pack(fill="both",expand=True,padx=16,pady=8)
        for i,p in enumerate(data["packs"]):
            mark="✓" if p["id"] in selected else " "
            listbox.insert("end",f"[{mark}] {p.get('category')} — {p.get('name')}")
            if p["id"] in selected:listbox.selection_set(i)
        def save_composition():
            indices=listbox.curselection()
            ids=[data["packs"][i]["id"] for i in indices]
            if not ids: messagebox.showwarning("Конструктор","Выберите хотя бы одну сборку."); return
            title=name.get().strip() or "Моя композиция"
            comp={"name":title,"pack_ids":ids,"created_at":datetime.now().isoformat(timespec="seconds")}
            data["compositions"].append(comp); save_data(); self.builder_selection=ids
            messagebox.showinfo("ZERO HELP","Композиция сохранена."); self.show_page("Конструктор")
        row=tk.Frame(f,bg=self.card_color); row.pack(anchor="w",padx=16,pady=(4,14))
        self.button(row,"Сохранить композицию",save_composition,True).pack(side="left",padx=(0,8))
        self.button(row,"Сбросить выбор",lambda:(setattr(self,"builder_selection",[]),self.show_page("Конструктор"))).pack(side="left")
        for comp in data["compositions"]:
            c=self.card(self.content,comp.get("name","Композиция"),"Состав: "+", ".join(next((p["name"] for p in data["packs"] if p["id"]==pid),pid) for pid in comp.get("pack_ids",[])))
            self.button(c,"Экспорт JSON",lambda x=comp:self.export_composition(x)).pack(anchor="w",padx=16,pady=(0,12))

    def export_composition(self,c):
        path=filedialog.asksaveasfilename(defaultextension=".json",initialfile="zerohelp-composition.json",filetypes=[("JSON","*.json")])
        if path:Path(path).write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding="utf-8")


    def page_editor(self):
        self.heading("Редактор интерфейсов","Создавайте макеты HUD на холсте: добавляйте блоки, подписи и индикаторы, перемещайте их мышью и сохраняйте проект в ZERO HELP.")
        toolbar=tk.Frame(self.content,bg="#101014"); toolbar.pack(fill="x",pady=(0,10))
        self.button(toolbar,"＋ Панель",lambda:self.editor_add("panel")).pack(side="left",padx=3)
        self.button(toolbar,"＋ Текст",lambda:self.editor_add("text")).pack(side="left",padx=3)
        self.button(toolbar,"＋ Индикатор",lambda:self.editor_add("bar")).pack(side="left",padx=3)
        self.button(toolbar,"Изменить элемент",self.editor_edit_selected).pack(side="left",padx=3)
        self.button(toolbar,"Удалить",self.editor_delete_selected).pack(side="left",padx=3)
        self.button(toolbar,"Сохранить проект",self.editor_save,True).pack(side="right",padx=3)
        self.button(toolbar,"Экспорт JSON",self.editor_export).pack(side="right",padx=3)

        workspace=tk.Frame(self.content,bg="#101014"); workspace.pack(fill="both",expand=True)
        left=tk.Frame(workspace,bg=self.panel); left.pack(side="left",fill="both",expand=True,padx=(0,12))
        tk.Label(left,text="ПРЕДПРОСМОТР  •  960 × 540",bg=self.panel,fg=self.muted,font=("Segoe UI",9,"bold")).pack(anchor="w",padx=12,pady=8)
        self.editor_canvas=tk.Canvas(left,width=960,height=540,bg="#121820",highlightthickness=1,highlightbackground=self.line)
        self.editor_canvas.pack(fill="both",expand=True,padx=10,pady=(0,10))
        right=tk.Frame(workspace,bg=self.panel,width=260); right.pack(side="right",fill="y"); right.pack_propagate(False)
        tk.Label(right,text="ПРОЕКТЫ HUD",bg=self.panel,fg=self.fg,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=12,pady=(12,6))
        names=[x.get("name","Без названия") for x in data.get("hud_projects",[])]
        self.editor_project_var=tk.StringVar(value=names[0] if names else "")
        self.editor_project_combo=ttk.Combobox(right,textvariable=self.editor_project_var,values=names,state="readonly")
        self.editor_project_combo.pack(fill="x",padx=12,pady=4)
        self.button(right,"Открыть выбранный",self.editor_load).pack(fill="x",padx=12,pady=4)
        self.button(right,"Удалить проект",self.editor_delete_project).pack(fill="x",padx=12,pady=4)
        tk.Label(right,text="КАК ПОЛЬЗОВАТЬСЯ",bg=self.panel,fg=self.fg,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=12,pady=(22,6))
        helptext="1. Добавьте панель, текст или индикатор.\\n2. Перетаскивайте элементы мышью.\\n3. Выберите элемент и измените его свойства.\\n4. Сохраните проект или экспортируйте JSON."
        tk.Label(right,text=helptext,bg=self.panel,fg=self.muted,justify="left",wraplength=225,font=("Segoe UI",9)).pack(anchor="w",padx=12)
        tk.Label(right,text="Макет — визуальный проект. Он не внедряется в игру и не меняет игровые файлы.",bg=self.panel,fg="#d59b9b",justify="left",wraplength=225,font=("Segoe UI",8)).pack(anchor="w",padx=12,pady=(18,8))

        if not hasattr(self,"editor_items"): self.editor_items=[]
        self.editor_selected=None
        self.editor_drag=None
        self.editor_draw()
        self.editor_canvas.bind("<Button-1>",self.editor_mouse_down)
        self.editor_canvas.bind("<B1-Motion>",self.editor_mouse_move)
        self.editor_canvas.bind("<ButtonRelease-1>",self.editor_mouse_up)

    def editor_add(self,kind):
        defaults={
            "panel":{"x":80,"y":70,"w":260,"h":110,"label":"Новая панель","color":"#252a34"},
            "text":{"x":110,"y":100,"w":240,"h":36,"label":"Текст интерфейса","color":"#f4f4f5"},
            "bar":{"x":120,"y":180,"w":230,"h":28,"label":"Индикатор 75%","color":"#ed3038"}
        }
        item=dict(defaults[kind]); item["kind"]=kind
        self.editor_items.append(item); self.editor_selected=len(self.editor_items)-1; self.editor_draw()

    def editor_draw(self):
        c=getattr(self,"editor_canvas",None)
        if not c:return
        c.delete("all")
        for x in range(0,961,40): c.create_line(x,0,x,540,fill="#1b2631")
        for y in range(0,541,40): c.create_line(0,y,960,y,fill="#1b2631")
        for i,item in enumerate(getattr(self,"editor_items",[])):
            x,y,w,h=[int(item.get(k,0)) for k in ("x","y","w","h")]
            color=item.get("color","#252a34"); selected=(i==self.editor_selected)
            outline=self.red if selected else "#667080"
            if item.get("kind")=="text":
                c.create_text(x,y,anchor="nw",text=item.get("label","Текст"),fill=color,font=("Segoe UI",15,"bold"),tags=(f"item{i}",))
                c.create_rectangle(x-4,y-4,x+w,y+h,outline=outline,dash=(3,3),tags=(f"item{i}",))
            elif item.get("kind")=="bar":
                c.create_rectangle(x,y,x+w,y+h,fill="#242a33",outline=outline,width=2,tags=(f"item{i}",))
                c.create_rectangle(x+3,y+3,x+int((w-6)*0.75),y+h-3,fill=color,outline="",tags=(f"item{i}",))
                c.create_text(x+8,y+h/2,text=item.get("label","Индикатор"),anchor="w",fill="#ffffff",font=("Segoe UI",9,"bold"),tags=(f"item{i}",))
            else:
                c.create_rectangle(x,y,x+w,y+h,fill=color,outline=outline,width=2,tags=(f"item{i}",))
                c.create_text(x+12,y+10,anchor="nw",text=item.get("label","Панель"),fill="#ffffff",font=("Segoe UI",11,"bold"),tags=(f"item{i}",))
            if selected:
                c.create_rectangle(x+w-7,y+h-7,x+w+7,y+h+7,fill=self.red,outline="white",tags=(f"item{i}",))

    def editor_mouse_down(self,event):
        if not self.editor_items:return
        x,y=self.editor_canvas.canvasx(event.x),self.editor_canvas.canvasy(event.y)
        for i in range(len(self.editor_items)-1,-1,-1):
            a=self.editor_items[i]; ax,ay=int(a["x"]),int(a["y"]); aw,ah=int(a["w"]),int(a["h"])
            if ax-6<=x<=ax+aw+8 and ay-6<=y<=ay+ah+8:
                self.editor_selected=i; self.editor_drag=(x-ax,y-ay); self.editor_draw(); return
        self.editor_selected=None; self.editor_drag=None; self.editor_draw()

    def editor_mouse_move(self,event):
        if self.editor_drag is None or self.editor_selected is None:return
        x,y=self.editor_canvas.canvasx(event.x),self.editor_canvas.canvasy(event.y)
        item=self.editor_items[self.editor_selected]
        item["x"]=max(0,min(930,int(x-self.editor_drag[0])))
        item["y"]=max(0,min(510,int(y-self.editor_drag[1])))
        self.editor_draw()

    def editor_mouse_up(self,event):
        self.editor_drag=None

    def editor_edit_selected(self):
        if self.editor_selected is None or self.editor_selected>=len(self.editor_items):
            messagebox.showinfo("Редактор","Сначала выберите элемент на холсте."); return
        item=self.editor_items[self.editor_selected]
        label=simpledialog.askstring("Свойства элемента","Название / подпись:",initialvalue=item.get("label",""))
        if label is not None:item["label"]=label
        color=simpledialog.askstring("Цвет элемента","Цвет в формате HEX, например #ed3038:",initialvalue=item.get("color","#ed3038"))
        if color is not None:
            if len(color)==7 and color.startswith("#"):
                try:int(color[1:],16); item["color"]=color
                except ValueError:messagebox.showwarning("Цвет","Неверный HEX-код. Цвет не изменён.")
            else:messagebox.showwarning("Цвет","Используйте формат #RRGGBB.")
        size=simpledialog.askstring("Размер элемента","Ширина и высота через запятую:",initialvalue=f"{item.get('w',220)},{item.get('h',90)}")
        if size:
            try:
                w,h=[max(20,min(900,int(v.strip()))) for v in size.split(",",1)]
                item["w"],item["h"]=w,h
            except Exception:messagebox.showwarning("Размер","Введите два целых числа, например 240,100.")
        self.editor_draw()

    def editor_delete_selected(self):
        if self.editor_selected is None:return
        self.editor_items.pop(self.editor_selected); self.editor_selected=None; self.editor_draw()

    def editor_save(self):
        name=simpledialog.askstring("Сохранить проект HUD","Название проекта:",initialvalue="Мой HUD")
        if not name:return
        project={"name":name,"items":[dict(x) for x in self.editor_items],"updated_at":datetime.now().isoformat(timespec="seconds")}
        existing=next((x for x in data["hud_projects"] if x.get("name")==name),None)
        if existing:
            if not messagebox.askyesno("Перезаписать",f"Проект «{name}» уже существует. Перезаписать?"):return
            existing.update(project)
        else:data["hud_projects"].append(project)
        save_data(); self.show_page("Редактор интерфейсов")

    def editor_load(self):
        name=self.editor_project_var.get()
        project=next((x for x in data.get("hud_projects",[]) if x.get("name")==name),None)
        if not project:return
        self.editor_items=[dict(x) for x in project.get("items",[])]; self.editor_selected=None; self.editor_draw()

    def editor_delete_project(self):
        name=self.editor_project_var.get()
        project=next((x for x in data.get("hud_projects",[]) if x.get("name")==name),None)
        if project and messagebox.askyesno("Удалить проект",f"Удалить «{name}»?"):
            data["hud_projects"].remove(project); save_data(); self.show_page("Редактор интерфейсов")

    def editor_export(self):
        path=filedialog.asksaveasfilename(defaultextension=".json",initialfile="zerohelp-hud.json",filetypes=[("JSON","*.json")])
        if path:
            payload={"name":"Экспортированный HUD","items":[dict(x) for x in getattr(self,"editor_items",[])]}
            Path(path).write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")

    def page_database(self):
        self.heading("База знаний","Личные заметки, памятки и документы. Добавляйте только материалы, которым доверяете.")
        top=tk.Frame(self.content,bg="#101014"); top.pack(fill="x",pady=(0,10))
        self.button(top,"＋ Добавить запись",self.add_entry,True).pack(side="left",padx=(0,8))
        self.button(top,"Импорт JSON",self.import_entries).pack(side="left")
        search=tk.StringVar(); ent=tk.Entry(top,textvariable=search,bg="#202027",fg=self.fg,insertbackground="white",relief="flat",width=38)
        ent.pack(side="right",ipady=8)
        listing=tk.Frame(self.content,bg="#101014"); listing.pack(fill="both",expand=True)
        def render(*_):
            for w in listing.winfo_children():w.destroy()
            q=search.get().lower()
            for item in data["database"]:
                if q and q not in (item.get("title","")+item.get("body","")).lower():continue
                f=self.card(listing,item.get("title","Без названия"),item.get("body",""))
                self.button(f,"Удалить",lambda x=item:self.delete_entry(x)).pack(anchor="w",padx=16,pady=(0,10))
        search.trace_add("write",render); render()

    def add_entry(self):
        title=simpledialog.askstring("Новая запись","Заголовок:")
        if not title:return
        body=simpledialog.askstring("Содержание","Текст записи:") or ""
        data["database"].append({"title":title,"body":body});save_data();self.show_page("База знаний")

    def import_entries(self):
        path=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if not path:return
        try:
            items=json.loads(Path(path).read_text(encoding="utf-8"))
            if isinstance(items,dict):items=[items]
            if not isinstance(items,list):raise ValueError("Ожидается объект или список JSON.")
            data["database"].extend(x for x in items if isinstance(x,dict) and x.get("title"))
            save_data();self.show_page("База знаний")
        except Exception as e:messagebox.showerror("Импорт",str(e))

    def delete_entry(self,item):
        if messagebox.askyesno("Удалить","Удалить эту запись?"):
            data["database"].remove(item);save_data();self.show_page("База знаний")

    def do_backup(self):
        p=backup_data();messagebox.showinfo(APP_NAME,f"Резервная копия создана:\n{p}" if p else "Данные сохранены.")

    def page_settings(self):
        self.heading("Настройки","Обслуживание локальных данных ZERO HELP.")
        f=self.card(self.content,"Резервные копии",f"Папка резервных копий: {BACKUPS}")
        self.button(f,"Создать копию",self.do_backup,True).pack(anchor="w",padx=16,pady=(0,8))
        self.button(f,"Открыть папку данных",lambda:os.startfile(ROOT)).pack(anchor="w",padx=16,pady=(0,12))
        g=self.card(self.content,"Экспорт и восстановление","Экспортируйте всю конфигурацию в JSON, чтобы перенести её на другой компьютер.")
        self.button(g,"Экспорт всех данных",self.export_all).pack(anchor="w",padx=16,pady=(0,8))
        self.button(g,"Импорт данных",self.import_all).pack(anchor="w",padx=16,pady=(0,12))
        h=self.card(self.content,"Сброс приложения","Перед сбросом автоматически создаётся резервная копия. Игровые файлы не затрагиваются.")
        self.button(h,"Сбросить настройки",self.reset_data).pack(anchor="w",padx=16,pady=(0,12))
        tk.Label(self.content,text="ZERO HELP хранит только локальные профили, описания сборок и заметки. Прямое изменение игры, памяти процесса и обход защит не выполняются.",bg="#101014",fg=self.muted,wraplength=900,justify="left").pack(anchor="w",pady=10)

    def export_all(self):
        path=filedialog.asksaveasfilename(defaultextension=".json",initialfile="zerohelp-backup.json",filetypes=[("JSON","*.json")])
        if path:Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")

    def import_all(self):
        path=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if not path:return
        try:
            incoming=merge_defaults(json.loads(Path(path).read_text(encoding="utf-8")))
            backup_data();data.clear();data.update(incoming);save_data();self.show_page("Главная")
        except Exception as e:messagebox.showerror("Импорт данных",str(e))

    def reset_data(self):
        if messagebox.askyesno("Подтверждение","Сбросить все настройки ZERO HELP?"):
            backup_data();data.clear();data.update(json.loads(json.dumps(DEFAULT,ensure_ascii=False)));save_data();self.show_page("Настройки")

if __name__=="__main__":
    ZeroHelp().mainloop()
