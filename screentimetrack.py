import PySide6.QtWidgets as w, win32com.client as cl
from PySide6.QtCore import Qt, QTimer, QDate, QByteArray, QLockFile
from PySide6.QtGui import QIcon, QFont, QFontMetrics, QIntValidator, QPixmap
import time, win32api, win32gui, sqlalchemy as db, sqlalchemy.orm as orm, threading, collections, os, getpass, sys, base64
os.makedirs(fr'C:\Users\{getpass.getuser()}\AppData\Local\Screen Time Tracker', exist_ok=True)
lock = QLockFile(fr'C:\Users\{getpass.getuser()}\AppData\Local\Screen Time Tracker\tracker.lock')
if not lock.tryLock(0):
    sys.exit()
engine = db.create_engine(f"sqlite:///C:/Users/{getpass.getuser()}/AppData/Local/Screen Time Tracker/screentime.db", echo=False)
class Base(orm.DeclarativeBase):
    pass
class ScreenTimeDBRaw(Base):
    __tablename__ = 'records'
    id = db.Column(db.Integer, primary_key = True, autoincrement=True)
    date = db.Column(db.String, unique=True)
    day = db.Column(db.String)
    screentime_dict = db.Column(db.PickleType)
Base.metadata.create_all(engine)
leapmodic = {0:31, 1:29, 2:31, 3:30, 4:31, 5:30, 6:31, 7:31, 8:30, 9:31, 10:30}
modic = {0:31, 1:28, 2:31, 3:30, 4:31, 5:30, 6:31, 7:31, 8:30, 9:31, 10:30}
name = os.path.splitext(os.path.basename(sys.executable))[0]+'.lnk'
stop = False
wb = False
r = False
sbc = False
icon = "iVBORw0KGgoAAAANSUhEUgAAAGAAAABgCAYAAADimHc4AAAgAElEQVR4nOy8e4xt133f9/n91lp773POzNwX7yUpUjZF6y3ZsfxUojiUgsApCicpWkgF4tiykUZBghopmrYp2qCeoEHaNH+0aIqiDwRo/0hRiH0ZKNIUTUopfkiWRFl+kHqQoijeS17eB++9M3PmnLP3Wuv36x9rz6WSuqnoWHQfOcCQd2YuefZZv7V+j+9jwT99/dPX/59f8v+g9/bfk6f4PX696QHww0N98r3PyPv4aOB9AO+j++Y35ejqVXvhwgV79tln/fDw0N7s5/q9er3ZAZBDEA6Bw/aDn796tb9x547+g7/6V3fPPvmk0371TwPwnXy/T37yMJ079/j597/jPRey5UtlV2TVD/e+8hu/fvTy9uXj/DzT6pln8seefLK+yc/3pr/erAAIc44/PPyZ4U//1F946/Wrz//Bl1584QeOj+4+vt2uu8XeantwsH/ze777sV978OGHf/P8xUtfXz7w/TeA8iY94+/JK74J7yFPPfVU+MhHPlI/+lH0z/yZP3/51otf/9Ff//yvfOzaiy9835R351U9mFfv+n66d+PqDz30lrd87eFHHv38nRuf/V9/8X/+9Df+xJ/+S6f8fzQtvakn4N43f+PCrdsv/8gXP//ZP/Vrn//lP356cmd/b7GQ1KmDMZUiq4NzZW+12q0Ozl1/17u/939/29vf9akg/Vefef4rN2xc7PLda7unr39qeu8zl/2sZgB8a12Zv/1/RcDetBrw1OFhfN/H/9n3f+4zv/SnvvSrv/gnb7360kPn9vq67KIqLiZGrlU0pCpBtHiQi5curx9569uuXr784DdT6l4JGu8F0dtKuDk5OeCucfBqFRWx2MXSd6mgYYopXd1/4MKtWFebz/3ib+Y//W/9tA3XsA58Ac4Pwv7T+Kfa4xktRTrfki7fjNebkoI++dGP6pWPvle3683lm69efeet125cXC56W3WxBEosZYwuMMToi72+jOPUdUHYnd7de/nF/M5bt649Bjp5lSnFblRJO1CrtRBTBMdFtA6pKxq0aIpjN/RXYzdcWwx7Ny8/dP7of/tv/4dtv1hu9w9WW0VHE8+r1E9UsqG7b1y9evc/+1v/9WYb63TupC/XeKY++eSzhe/wSfpOB0AALr/vz8vyJrpeHV84vnfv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"
def getico():
    data = QByteArray(base64.b64decode(icon))
    pixmap = QPixmap()
    pixmap.loadFromData(data)
    return QIcon(pixmap)
class Track:
    today = ''
    days = ('Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday')
    @staticmethod
    def dayUpdate(current_dict):
        global win
        t = win32api.GetLocalTime()
        with orm.Session(engine) as session:
            row = session.scalar(db.select(ScreenTimeDBRaw).order_by(ScreenTimeDBRaw.id.desc()))
            if row is not None:
                session.execute(db.update(ScreenTimeDBRaw).where(ScreenTimeDBRaw.date==Track.today).values(screentime_dict=current_dict.copy(), day = Track.days[t[2]]))
                session.commit()
        day = str(t[3])
        month = str(t[1])
        if int(day)<10:
            day = '0'+day
        if int(month)<10:
            month = '0'+month
        Track.today = str(t[0])+'-'+day+'-'+month
        with orm.Session(engine) as session:
            row = session.scalar(db.select(ScreenTimeDBRaw).order_by(ScreenTimeDBRaw.id.desc()))
            if row is None or row.date != Track.today:
                session.execute(db.insert(ScreenTimeDBRaw).values(date=Track.today, screentime_dict=collections.defaultdict(int), day = Track.days[t[2]]))
                session.commit()
                if r:
                    win.date.setMaximumDate(QDate.currentDate())
                    win.date.setDate(QDate.currentDate())
                    win.df.setText("1")
                    win.head1.setText("day  from")
                    win.search(False)
                    win.screentime()
                return collections.defaultdict(int)
            else:
                return row.screentime_dict 
    @staticmethod
    def recordUpdate(current_dict):
        global stop, wb
        while True and not stop:
            if wb:
                continue
            t=win32api.GetLocalTime()
            with orm.Session(engine) as session:
                session.execute(db.update(ScreenTimeDBRaw).where(ScreenTimeDBRaw.date==Track.today).values(screentime_dict=current_dict.copy(), day = Track.days[t[2]]))
                session.commit()
            time.sleep(29)
    @staticmethod
    def timeUpdate(current_dict):
        global stop
        while True and not stop:
            a = time.perf_counter()
            time.sleep(0.5)
            win = win32gui.GetWindowText(win32gui.GetForegroundWindow())
            b = time.perf_counter()
            current_dict[win] = current_dict[win]+float(f'{(b-a):.10f}')
    @staticmethod
    def checkTime(current_dict):
        global stop, wb
        while True and not stop:
            t=win32api.GetLocalTime()
            if t[4]==23 and t[5]==59 and t[6]==59:
                wb = True
                while True:
                    if Track.dayUpdate(current_dict)==collections.defaultdict(int):
                        current_dict.clear()
                        wb = False
                        break
                    time.sleep(0.2)
            time.sleep(0.4)
    @staticmethod
    def start():
        global stop
        stop = False
        current_dict = Track.dayUpdate({})
        timeChecker = threading.Thread(target=Track.checkTime, args = (current_dict,))
        recordUpdater = threading.Thread(target=Track.recordUpdate, args = (current_dict,), daemon=True)
        timeUpdater = threading.Thread(target=Track.timeUpdate, args = (current_dict,))
        timeChecker.start()
        timeUpdater.start()
        recordUpdater.start()
    @staticmethod
    def stop():
        global stop
        stop = True
class Setup:
    @staticmethod
    def start_menu(choice):
        if choice:
            shortcut = cl.Dispatch("WScript.Shell").CreateShortCut(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\{name}")
            shortcut.TargetPath = sys.executable
            shortcut.save()
        else:
            if os.path.exists(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\{name}"):
                os.remove(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\{name}")
    @staticmethod
    def start_up(choice):
        if choice:
            shortcut = cl.Dispatch("WScript.Shell").CreateShortCut(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\{name}")
            shortcut.TargetPath = sys.executable
            shortcut.save()
        else:
            if os.path.exists(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\{name}"):
                os.remove(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\{name}")     
class Output:
    @staticmethod
    def isleap(y):
        if y%4!=0:
            return False
        if y%100==0 and y%400!=0:
            return False
        return True
    @staticmethod
    def output(start, days):
        with orm.Session(engine) as session:
            co = collections.Counter({})
            row1 = session.scalars(db.select(ScreenTimeDBRaw).where(ScreenTimeDBRaw.id==1)).one_or_none()
            md = row1.date if row1 is not None else Track.today
            while days>0:
                days-=1
                f=0
                row = session.scalars(db.select(ScreenTimeDBRaw).where(ScreenTimeDBRaw.date==start)).one_or_none()
                if start == md:
                    f=1
                if int(start[5:7])==1:
                    if int(start[8:])==1:
                        start=str(int(start[0:4])-1)+"-31-12"
                    else:
                        start = start[:5]+str(leapmodic[int(start[8:])-2] if Output.isleap(int(start[0:4])) else modic[int(start[8:])-2])+'-'+ str('0'+str(int(start[8:])-1))[-2:]
                else:
                    start = start[0:5]+ str('0'+str(int(start[5:7])-1))[-2:]+start[7:]
                if row is None: 
                    continue
                t = collections.defaultdict(int)
                for i, j in row.screentime_dict.items():
                    if ' — ' in i:
                        i=i[len(i)-i[::-1].index(' — '):]
                    elif ' - ' in i:
                        i=i[len(i)-i[::-1].index(' - '):]
                    elif i=='':
                        continue
                    t[i] += j
                co.update(t)
                if f==1:
                    break
            return dict(sorted(co.items(), key = lambda x: x[1], reverse=True))   
    @staticmethod
    def sum(d):
        t=0
        for i, v in d.items():
            t+=v
        return t
class Window(w.QStackedWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ti = w.QSystemTrayIcon(self)
        self.setWindowFlag(Qt.WindowType.Popup)
        self.setWindowIcon(QIcon())
        self.left, self.top, self.right, self.bottom=win32gui.GetWindowRect(win32gui.FindWindow("Shell_TrayWnd", None))
        self.ti.setIcon(getico())
        self.screen = w.QApplication.primaryScreen().geometry()
        self.resize(int(self.screen.width()/2.47), int(self.screen.height()/1.2))
        x = (self.screen.width() -int(self.screen.width()/2.47))
        y = self.screen.height()-int((self.bottom-self.top)/w.QApplication.primaryScreen().devicePixelRatio())-int(self.screen.height()/1.2)
        self.move(x, y)
        self.is_tracking = True
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.build_ui()
        self.rt = QTimer(self)
        self.rt.timeout.connect(self.screentime)
        self.rt.timeout.connect(lambda: self.search(True))
        self.rt.start(30000)
        self.ti.show()
        self.ti.activated.connect(self.clicked)
    def build_ui(self):
        self.front_page = self.build_front_page()
        self.stats_page = self.build_stats_page()
        self.front_page.setSizePolicy(w.QSizePolicy.Policy.Ignored, w.QSizePolicy.Policy.Ignored)
        self.stats_page.setSizePolicy(w.QSizePolicy.Policy.Ignored, w.QSizePolicy.Policy.Ignored)
        self.addWidget(self.front_page)
        self.addWidget(self.stats_page)
        self.setCurrentWidget(self.front_page)
    def build_front_page(self):
        page = w.QWidget()
        layout = w.QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(10)
        title = w.QLabel("Screen Time Tracker")
        title_font = QFont()
        title_font.setPointSize(30)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addSpacing(10)
        line1 = w.QLabel("To minimise the app, click anywhere outside of the app interface.")
        line1f = QFont()
        line1f.setPointSize(14)
        line1.setFont(line1f)
        line1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        line1.setWordWrap(True)
        layout.addWidget(line1)
        layout.addSpacing(10)
        line2 = w.QLabel("This app runs in the background to track your screen time and can be accessed from the system tray.")
        line2.setWordWrap(True)
        line2f = QFont()
        line2f.setPointSize(14)
        line2.setFont(line2f)
        line2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        line2.setWordWrap(True)
        layout.addWidget(line2)
        layout.addSpacing(10)
        line5 = w.QLabel("To completely close the app, click below.")
        line5.setAlignment(Qt.AlignmentFlag.AlignCenter)
        line5f = QFont()
        line5f.setPointSize(14)
        line5.setFont(line5f)
        layout.addWidget(line5)
        layout.addSpacing(10)
        close_btn = w.QPushButton("Close App")
        font = close_btn.font()
        font.setPointSize(12)
        close_btn.setFont(font)
        close_btn.setStyleSheet("padding: 6px;")
        close_btn.clicked.connect(self.close_app)
        layout.addWidget(close_btn)
        layout.addSpacing(10)
        line3 = w.QLabel("Click this button to toggle screen-time tracking.")
        line3f = QFont()
        line3f.setPointSize(14)
        line3.setFont(line3f)
        line3.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(line3)
        layout.addSpacing(10)
        self.toggle_btn = w.QPushButton("Tracking" if self.is_tracking else "Not Tracking")
        font = self.toggle_btn.font()
        font.setPointSize(12)
        self.toggle_btn.setFont(font)
        self.toggle_btn.setStyleSheet("padding: 6px;")
        self.toggle_btn.clicked.connect(self.toggle_tracking)
        layout.addWidget(self.toggle_btn)
        title1 = w.QLabel("Today's Screen Time Usage")
        title1_font = QFont()
        title1_font.setPointSize(20)
        title1_font.setBold(True)
        title1.setFont(title1_font)
        layout.addSpacing(10)
        title1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title1)
        t = int(Output.sum(Output.output(Track.today, 1)))
        self.time = w.QLabel(str(t//60//60)+'h '+str(t//60%60)+'m')
        timef = QFont()
        timef.setPointSize(18)
        self.time.setFont(timef)
        self.time.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.time)
        ntb = w.QPushButton("Detailed Statistics")
        font = ntb.font()
        font.setPointSize(12)
        ntb.setFont(font) 
        ntb.setStyleSheet("padding: 6px;")
        ntb.clicked.connect(self.stat_click)
        layout.addWidget(ntb)
        layout.addStretch()
        row = w.QHBoxLayout()
        self.autostart_cb = w.QCheckBox("Run on Startup")
        font = self.autostart_cb.font()
        font.setPointSizeF(11.5)
        self.autostart_cb.setFont(font)
        if os.path.exists(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\{name}"):
            shortcut = cl.Dispatch("WScript.Shell").CreateShortCut(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\{name}")
            shortcut.TargetPath = sys.executable
            shortcut.save()
            self.autostart_cb.setChecked(True)
        self.autostart_cb.stateChanged.connect(self.autostart_toggled)
        row.addWidget(self.autostart_cb, alignment=Qt.AlignmentFlag.AlignLeft) 
        self.smcb = w.QCheckBox("Add to Start Menu")
        font = self.smcb.font()
        font.setPointSizeF(11.5)
        self.smcb.setFont(font)
        if os.path.exists(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\{name}"):
            shortcut = cl.Dispatch("WScript.Shell").CreateShortCut(fr"C:\Users\{getpass.getuser()}\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\{name}")
            shortcut.TargetPath = sys.executable
            shortcut.save()
            self.smcb.setChecked(True)
        self.smcb.stateChanged.connect(self.startup)
        row.addWidget(self.smcb, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addLayout(row)
        return page
    def build_stats_page(self):
        page = w.QWidget()
        layout = w.QVBoxLayout(page)
        row = w.QHBoxLayout()
        row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        head = w.QLabel("Last ")
        headf = QFont()
        headf.setPointSize(20)
        head.setFont(headf)
        row.addWidget(head)
        self.df = w.QLineEdit("1")
        self.df.returnPressed.connect(self.df.clearFocus)
        self.df.setSizePolicy(w.QSizePolicy.Policy.Fixed, w.QSizePolicy.Policy.Fixed)
        self.df.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.df.focusInEvent = lambda event: (w.QLineEdit.focusInEvent(self.df, event), QTimer.singleShot(0, self.df.selectAll))       
        self.df.textChanged.connect(lambda: self.df.setText("1") if int(self.df.text() or 0) < 1 else None)
        self.df.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dff = QFont()
        dff.setPointSize(20)
        self.df.setValidator(QIntValidator(1, 9999))
        self.df.setFont(dff)
        self.df.setStyleSheet("""
        QLineEdit {
        background: transparent;
        border: none; }""")
        self.df.setFixedWidth(QFontMetrics(self.df.font()).horizontalAdvance("00000"))
        self.df.setMaxLength(4)  
        row.addWidget(self.df)
        layout.addLayout(row)
        self.head1 = w.QLabel("day  from")
        head1f = QFont()
        head1f.setPointSize(20)
        self.head1.setFont(head1f)
        row.addWidget(self.head1)
        self.date = w.QDateEdit()
        self.date.setCalendarPopup(True)
        with orm.Session(engine) as session:
            row1 = session.scalars(db.select(ScreenTimeDBRaw).where(ScreenTimeDBRaw.id==1)).one_or_none()
            self.date.setMinimumDate(QDate.currentDate() if row1 is None else QDate(int(row1.date[0:4]), int(row1.date[8:]), int(row1.date[5:7])))
        self.date.setKeyboardTracking(False)
        self.date.setDate(QDate.currentDate())
        self.date.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.date.setMaximumDate(QDate.currentDate())
        self.date.setStyleSheet("""
        QDateEdit {
        background: transparent;
        border: none; }""")
        datef = QFont()
        datef.setPointSize(20)
        self.date.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date.lineEdit().returnPressed.connect(self.date.clearFocus)
        self.date.setFont(datef)
        row.addWidget(self.date)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.addSpacing(10)
        ph = w.QLabel("Click on the day count and/or date to edit them.")
        phf = QFont()
        phf.setPointSize(14)
        ph.setFont(phf)
        ph.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(ph)
        layout.addSpacing(10)
        self.sb = w.QPushButton("Search")
        font = self.sb.font()
        font.setPointSize(12)
        self.sb.setFont(font)
        self.sb.clicked.connect(lambda: self.search(False))
        layout.addWidget(self.sb)
        layout.addSpacing(10)
        row = w.QHBoxLayout()
        row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tts = w.QLabel("Results: ")
        ttsf = QFont()
        ttsf.setPointSize(16)
        tts.setFont(ttsf)
        row.addWidget(tts)
        back_btn = w.QPushButton("< Back")
        bf = QFont()
        bf.setPointSize(12)
        back_btn.setFont(bf)
        back_btn.setSizePolicy(w.QSizePolicy.Policy.Fixed, w.QSizePolicy.Policy.Fixed)
        back_btn.clicked.connect(self.back_click)
        t = int(Output.sum(Output.output(Track.today, 1)))
        self.dt = w.QLabel(str(t//60//60)+'h '+str(t//60%60)+'m')
        timef = QFont()
        timef.setPointSize(16)
        self.dt.setFont(timef)
        self.dt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(self.dt)
        layout.addLayout(row)
        layout.addSpacing(10)
        self.sca = w.QScrollArea()
        self.sca.setWidgetResizable(True)
        con = w.QWidget()
        conl = w.QVBoxLayout(con)
        da = self.date.date().toString("yyyy-dd-MM")
        for i, j in Output.output(da, int(self.df.text())).items():
            row = w.QHBoxLayout()
            ttl = w.QLabel(i)
            ttl.setWordWrap(True)
            ttlf = QFont()
            ttlf.setPointSize(13)
            ttl.setFont(ttlf)
            ttl1 = w.QLabel(str(int(j)//60//60)+'h  '+str('0'+str(int(j)//60%60))[-2:]+'m  '+str('0'+str(int(j)%60))[-2:]+'s')
            ttl1.setSizePolicy(w.QSizePolicy.Policy.Fixed, w.QSizePolicy.Policy.Preferred)
            ttl1f = QFont()
            ttl1f.setPointSize(13)
            ttl1.setFont(ttl1f)
            ttl.setFixedWidth(self.sca.viewport().width()-QFontMetrics(ttl1.font()).horizontalAdvance(ttl1.text())*1.35)
            if QFontMetrics(ttl.font()).horizontalAdvance(ttl.text())>ttl.width():
                ti = ''
                for ch in i:
                    ti+=ch+'\u200B'
                ttl.setText(ti)
            row.addWidget(ttl, stretch=1)
            row.addWidget(ttl1)
            conl.addLayout(row)
            conl.addWidget(w.QLabel(""))
        conl.addStretch()
        self.sca.setWidget(con)
        layout.addWidget(self.sca, stretch=1)
        layout.addSpacing(10)
        layout.addWidget(back_btn)
        return page
    def search(self, timer):
        p = self.sca.verticalScrollBar().value()
        if self.df.text().strip()=="1":
            self.head1.setText("day  from")
        else:
            self.head1.setText("days  from")
        da = self.date.date().toString("yyyy-dd-MM")
        t = int(Output.sum(Output.output(da, int(self.df.text()))))
        self.dt.setText(str(t//60//60)+'h '+str(t//60%60)+'m')
        con = w.QWidget()
        conl = w.QVBoxLayout(con)
        da = self.date.date().toString("yyyy-dd-MM")
        self.sb.setEnabled(False)
        for i, j in Output.output(da, int(self.df.text())).items():
            row = w.QHBoxLayout()
            ttl = w.QLabel(i)
            ttl.setWordWrap(True)
            ttlf = QFont()
            ttlf.setPointSize(13)
            ttl.setFont(ttlf)
            ttl1 = w.QLabel(str(int(j)//60//60)+'h  '+str('0'+str(int(j)//60%60))[-2:]+'m  '+str('0'+str(int(j)%60))[-2:]+'s')
            ttl1.setSizePolicy(w.QSizePolicy.Policy.Fixed, w.QSizePolicy.Policy.Preferred)
            ttl1f = QFont()
            ttl1f.setPointSize(13)
            ttl1.setFont(ttl1f)
            ttl.setFixedWidth(self.sca.viewport().width()-QFontMetrics(ttl1.font()).horizontalAdvance(ttl1.text())*1.35)
            if QFontMetrics(ttl.font()).horizontalAdvance(ttl.text())>ttl.width():
                ti = ''
                for ch in i:
                    ti+=ch+'\u200B'
                ttl.setText(ti)
            row.addWidget(ttl, stretch=1)
            row.addWidget(ttl1)
            conl.addLayout(row)
            conl.addWidget(w.QLabel(""))
        conl.addStretch()
        self.sca.setWidget(con)
        if timer:
            self.sca.verticalScrollBar().setValue(p)
        self.sb.setEnabled(True)
    def autostart_toggled(self, state):
        if state == Qt.CheckState.Checked.value:
            Setup.start_up(True)
        else:
            Setup.start_up(False)
    def startup(self, state):
        if state == Qt.CheckState.Checked.value:
            Setup.start_menu(True)
        else:
            Setup.start_menu(False)
    def screentime(self):
        t = int(Output.sum(Output.output(Track.today, 1)))
        self.time.setText(str(t//60//60)+'h '+str(t//60%60)+'m')
    def close_app(self):
        Track.stop()
        w.QApplication.quit()
    def toggle_tracking(self):
        self.is_tracking = not self.is_tracking
        self.toggle_btn.setEnabled(False)
        QTimer.singleShot(1050, lambda: self.toggle_btn.setEnabled(True))
        if self.is_tracking:
            self.toggle_btn.setText("Tracking")
            Track.start()
        else:
            self.toggle_btn.setText("Not Tracking")
            Track.stop()
    def back_click(self):
        self.setCurrentWidget(self.front_page)
        self.resize(int(self.screen.width()/2.47), int(self.screen.height()/1.2))
        x = (self.screen.width() -int(self.screen.width()/2.47))
        y = self.screen.height()-int((self.bottom-self.top)/w.QApplication.primaryScreen().devicePixelRatio())-int(self.screen.height()/1.2)
        self.move(x, y)
    def stat_click(self):
        global sbc
        self.setCurrentWidget(self.stats_page)
        self.resize(int(self.screen.width()/2.47), int(self.screen.height()/1.2))
        x = (self.screen.width() -int(self.screen.width()/2.47))
        y = self.screen.height()-int((self.bottom-self.top)/w.QApplication.primaryScreen().devicePixelRatio())-int(self.screen.height()/1.2)
        if not sbc:
            QTimer.singleShot(0, lambda: self.search(False))
            sbc = True
        self.move(x, y)
    def clicked(self, reason):
        if reason == w.QSystemTrayIcon.ActivationReason.Trigger:
            self.screentime()
            self.search(True)
            self.show()
            self.activateWindow()
if __name__ == "__main__":
    global win
    Track.start()
    app = w.QApplication()
    win = Window()
    r = True
    app.exec()

    









