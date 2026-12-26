"""Optional v1.027.0 navigation and theme layer; conversion logic is unchanged."""

import json

from PySide6.QtCore import Qt, QSettings

from PySide6.QtGui import QColor

from PySide6.QtWidgets import (QApplication,QWidget,QVBoxLayout,QHBoxLayout,QPushButton,

    QLabel,QDialog,QComboBox,QColorDialog,QLineEdit,QFormLayout,QDialogButtonBox,QInputDialog,QMessageBox)



STORE = QSettings('RonnyDesmedt','DXFtoQET')

PRESETS = {

 'Default': ['#edf3f8','#142c46','#0078d4','#ffffff','#103f70'],

 'Licht': ['#f6f8fb','#1b2838','#2875bd','#ffffff','#dce7f2'],

 'Donker': ['#182331','#edf5ff','#297cce','#26364a','#101a27'],

 'DXF-to-QET Blue & Green': ['#e3f3ff','#142c46','#0078d4','#ffffff','#103f70'],

}

FIELDS = ['Achtergrond','Tekst','Accent','Panelen','Navigatie']



def custom():

 try:

  data=json.loads(STORE.value('gui/custom_themes','{}'))

  return {k:v for k,v in data.items() if isinstance(v,list) and len(v)==5 and all(QColor(c).isValid() for c in v)}

 except (ValueError,TypeError): return {}



def theme_names(): return list(PRESETS)+list(custom())+['Systeem']



def apply_theme(app, name):

 if name == 'Systeem': app.setStyleSheet('');return

 colors=(PRESETS | custom()).get(name,PRESETS['Default'])

 bg,fg,accent,panel,nav=colors

 light=QColor(accent).lighter(135).name();dark=QColor(accent).darker(155).name()

 app.setStyleSheet(f"""QWidget {{background:{bg};color:{fg};font-size:10pt;}}

 QMainWindow,QDialog {{background:{bg};}}

 QGroupBox,QTabWidget::pane,QTreeWidget,QListWidget,QPlainTextEdit,QGraphicsView,

 QLineEdit,QComboBox,QTextBrowser,QTableWidget {{background:{panel};color:{fg};border:1px solid {nav};border-radius:5px;}}

 QPushButton {{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {light},stop:0.45 {accent},stop:1 {dark});color:white;

 border:1px solid {dark};border-top:2px solid {light};border-bottom:3px solid {dark};border-radius:8px;padding:7px 12px;font-weight:600;}}

 QPushButton:hover {{border:2px solid {light};}}

 QPushButton:pressed {{padding-top:9px;padding-bottom:5px;background:{dark};}}

 QTabBar::tab {{background:{nav};color:white;padding:9px 12px;border-radius:4px;}}

 QTabBar::tab:selected {{background:{accent};}}

 QSplitter::handle {{background:{nav};}}

 """)



def configure(window):

 dlg=QDialog(window);dlg.setWindowTitle('About - Interface en thema');dlg.resize(460,370)

 lay=QVBoxLayout(dlg);lay.addWidget(QLabel('DXF-to-QET Converter v'+__import__('dxfqet').__version__))

 form=QFormLayout();lay.addLayout(form)

 mode=QComboBox();mode.addItems(['Nieuwe GUI','Oude GUI']);mode.setCurrentIndex(0 if STORE.value('gui/mode','new')=='new' else 1)

 form.addRow('Interface',mode)

 theme=QComboBox();theme.addItems(theme_names());theme.setCurrentText(STORE.value('gui/theme','DXF-to-QET Blue & Green'));form.addRow('Thema',theme)

 def change_theme(name):

  STORE.setValue('gui/theme',name);apply_theme(QApplication.instance(),name)

 theme.currentTextChanged.connect(change_theme)

 def change_mode(i):

  STORE.setValue('gui/mode','new' if i==0 else 'old')

  QMessageBox.information(dlg,'Interface','Herstart de applicatie om de GUI te wisselen.')

 mode.currentIndexChanged.connect(change_mode)

 def edit():

  name,ok=QInputDialog.getText(dlg,'Thema Creator','Naam eigen thema:')

  name=name.strip()

  if not ok or not name:return

  if name in PRESETS or name=='Systeem': QMessageBox.warning(dlg,'Naam','Kies een andere naam.');return

  data=custom();values=list(data.get(name,PRESETS['DXF-to-QET Blue & Green']))

  for i,label in enumerate(FIELDS):

   color=QColorDialog.getColor(QColor(values[i]),dlg,label)

   if not color.isValid():return

   values[i]=color.name()

  data[name]=values;STORE.setValue('gui/custom_themes',json.dumps(data));theme.clear();theme.addItems(theme_names());theme.setCurrentText(name)

 def remove():

  name=theme.currentText();data=custom()

  if name in data:

   del data[name];STORE.setValue('gui/custom_themes',json.dumps(data));theme.clear();theme.addItems(theme_names());theme.setCurrentText('Default')

 row=QHBoxLayout();lay.addLayout(row)

 create=QPushButton('Kleurkiezer / Thema Creator');create.clicked.connect(edit);row.addWidget(create)

 delete=QPushButton('Verwijder eigen thema');delete.clicked.connect(remove);row.addWidget(delete)

 lay.addWidget(QLabel('Thema wordt toegepast op alle pagina’s. GUI-wissel na herstart.'))

 close=QDialogButtonBox(QDialogButtonBox.StandardButton.Close);close.rejected.connect(dlg.reject);lay.addWidget(close);dlg.exec()



def setup(window):

 app=QApplication.instance()

 mode=STORE.value('gui/mode','new')

 if mode=='new':

  # Shell has no .tabs: locate the actual tab widget safely.

  from PySide6.QtWidgets import QTabWidget

  tabs = getattr(window, 'tabs', None)

  if not isinstance(tabs, QTabWidget):

   candidates = window.findChildren(QTabWidget)

   tabs = max(candidates, key=lambda t: t.count(), default=None)

  if tabs is not None:

   tabs.setTabPosition(QTabWidget.TabPosition.West)

   tabs.setDocumentMode(True)

   tabs.setMinimumWidth(450)

  window.resize(1500,940)

  if hasattr(window,'preview_tabs'):

   window.preview_tabs.setMinimumHeight(360)

  # Existing pages, widgets and signal connections remain the source of truth.

 if mode=='new': install_eight_page_navigation(window)
 window.menuBar().addAction('Interface / Thema',lambda:configure(window))

 apply_theme(app,STORE.value('gui/theme','DXF-to-QET Blue & Green'))



def install_eight_page_navigation(window):
 """GUI-only navigation: preserve original conversion widgets and callbacks."""
 from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget, QLabel, QPushButton, QPlainTextEdit, QTabWidget
 from PySide6.QtCore import Qt
 from PySide6.QtGui import QFont
 outer=window.centralWidget().layout()
 old=outer.itemAt(0).layout()
 if old is None: return
 while old.count():
  item=old.takeAt(0)
  if item.widget(): item.widget().hide()
 outer.removeItem(old)
 nav=QHBoxLayout();outer.insertLayout(0,nav)
 stack=window.stack
 def page(title,description):
  w=QWidget();lay=QVBoxLayout(w);heading=QLabel(title);f=heading.font();f.setPointSize(16);f.setBold(True);heading.setFont(f);lay.addWidget(heading);lay.addWidget(QLabel(description));return w,lay
 # ABOUT_POWERPOINT_V10277: slide 1, logo left and scrollable GitHub README right.
 from PySide6.QtWidgets import QTextBrowser, QSplitter, QSizePolicy
 from PySide6.QtGui import QPixmap
 from PySide6.QtCore import QTimer
 from pathlib import Path
 about=QWidget()
 al=QHBoxLayout(about)
 al.setContentsMargins(8,8,8,8)
 splitter=QSplitter(Qt.Orientation.Horizontal,about)
 logo=QLabel()
 logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
 logo.setMinimumWidth(210)
 logo.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding)
 try:
  from .shortcut_helper import resource_path
  pix=QPixmap(str(resource_path('dxftoqet_logo.png')))
  if pix.isNull():
   pix=QPixmap(str(resource_path('DXFtoQET_Icon.ico')))
  if not pix.isNull():
   logo.setPixmap(pix.scaled(430,430,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
  else: logo.setText('DXF to QET Converter')
 except Exception:
  logo.setText('DXF to QET Converter')
 readme=QTextBrowser()
 readme.setObjectName('about_github_readme')
 readme.setOpenExternalLinks(True)
 readme.setReadOnly(True)
 readme.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
 splitter.addWidget(logo)
 splitter.addWidget(readme)
 splitter.setStretchFactor(0,2)
 splitter.setStretchFactor(1,3)
 splitter.setSizes([560,840])
 al.addWidget(splitter,1)
 github='https://github.com/rdsivd/DXFtoQET-2026-27'
 raw='https://raw.githubusercontent.com/rdsivd/DXFtoQET-2026-27/main/README.md'
 local_readme=Path(__file__).resolve().parent.parent/'README.md'
 if local_readme.is_file():
  try: readme.setMarkdown(local_readme.read_text(encoding='utf-8'))
  except OSError: pass
 if not readme.toPlainText().strip():
  readme.setHtml('<h2>DXF to QET Converter</h2><p>README: <a href="'+github+'">'+github+'</a></p><p>De online README wordt geladen.</p>')
 # Network fetch is asynchronous; no GUI blocking on slow/offline connections.
 from PySide6.QtCore import QObject, Signal, QRunnable, QThreadPool
 class _ReadmeSignals(QObject):
  ready=Signal(str)
 class _ReadmeJob(QRunnable):
  def __init__(self,signals):
   super().__init__();self.signals=signals
  def run(self):
   try:
    from urllib.request import Request,urlopen
    req=Request(raw,headers={'User-Agent':'DXFtoQET-About/1.027.7'})
    with urlopen(req,timeout=6) as response:
     text=response.read(1024*1024).decode('utf-8','replace')
    if text.strip(): self.signals.ready.emit(text)
   except Exception: pass
 signals=_ReadmeSignals(about)
 signals.ready.connect(readme.setMarkdown)
 QTimer.singleShot(0,lambda:QThreadPool.globalInstance().start(_ReadmeJob(signals)))
 # Reuse the real BlockInspector installed by Shell, not a duplicate placeholder.
 inspector=window.block_inspector
 collections,cl=page('QET ELMT collections','Elementcollecties blijven beschikbaar in de bestaande converterinterface.');cl.addStretch()
 log, ll=page('Log','Algemeen proceslog voor ELMT- en projectconversie.')
 dock=getattr(window,'process_log_dock',None)
 if dock is not None and dock.widget() is not None:
  panel=dock.widget()
  panel.setParent(log)
  dock.hide()
  ll.addWidget(panel,1)
 else:
  ll.addWidget(QLabel('Proceslog niet beschikbaar.'))
 # Existing stack order: Settings, ELMT, Project, Title blocks.
 assert stack.count()==5 and stack.widget(4) is inspector, 'Unexpected existing page order'
 for w in (collections,log,about):stack.addWidget(w)
 assert stack.count()==8 and stack.widget(7) is about, 'About page index mismatch'

 # GUI_COLLECTIONS_V10278: retain original conversion callbacks and models.
 from PySide6.QtWidgets import QSplitter, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QPushButton, QTabWidget
 from PySide6.QtCore import Qt
 legacy=window.elmt
 if not all(hasattr(legacy,k) for k in ('collection_trees','collection_preview','collection_tabs','preview_tabs')):
  raise RuntimeError('Existing collection widgets missing')
 # Move existing trees, not their models or signal handlers.
 if cl.count() and cl.itemAt(cl.count()-1).spacerItem(): cl.takeAt(cl.count()-1)
 # Column titles belong to their respective panels, not a spacing-dependent label.
 columns=QSplitter(Qt.Orientation.Horizontal,collections)
 for key,title in (('user','User'),('company','Company')):
  tree=legacy.collection_trees[key]
  index=legacy.collection_tabs.indexOf(tree)
  if index>=0: legacy.collection_tabs.removeTab(index)
  tree.setParent(collections)
  tree.setVisible(True)
  tree.setMinimumWidth(170)
 user=legacy.collection_trees['user'];company=legacy.collection_trees['company']
 center=QWidget();cv=QVBoxLayout(center)
 cv.addWidget(QLabel('Selected QET element'))
 # A dedicated preview keeps the converter's existing preview index intact.
 from .main import QETPreview
 collection_view=QETPreview()
 cv.addWidget(collection_view,1)
 def show_collection(key,index):
  from pathlib import Path
  path=Path(legacy.collection_models[key].filePath(index))
  if path.is_file() and path.suffix.lower()=='.elmt':
   legacy.select_element_for_properties(path)
   try: collection_view.show_element(path)
   except Exception: collection_view.scene().clear()
 user.clicked.connect(lambda index:show_collection('user',index))
 company.clicked.connect(lambda index:show_collection('company',index))
 # Existing double-click handlers from main.py open the QET element editor.
 # Do not connect a duplicate handler.
 left=QWidget();left_lay=QVBoxLayout(left);left_lay.addWidget(QLabel('User collection'));left_lay.addWidget(user,1)
 right=QWidget();right_lay=QVBoxLayout(right);right_lay.addWidget(QLabel('Company collection'));right_lay.addWidget(company,1)
 columns.addWidget(left);columns.addWidget(center);columns.addWidget(right)
 columns.setStretchFactor(0,1);columns.setStretchFactor(1,2);columns.setStretchFactor(2,1)
 columns.setSizes([350,700,350])
 cl.addWidget(columns,1)
 for tree in (user,company):
  tree.show()
 columns.show()
 actions=QHBoxLayout()
 refresh=QPushButton('Refresh collections');refresh.clicked.connect(legacy.refresh_collections)
 actions.addWidget(refresh)
 props=QPushButton('Element properties...');props.clicked.connect(legacy.edit_selected_element)
 actions.addWidget(props)
 cl.addLayout(actions)
 # Remove obsolete empty collection pane from conversion page.
 old_tabs=legacy.collection_tabs
 old_panel=old_tabs.parentWidget()
 if old_panel is not None and old_panel is not legacy: old_panel.hide()
 # Hide only the old properties control, leaving About and preview intact.
 legacy.properties_button.hide()
 # ELMT layout: keep four file actions on the first row; options on the second.
 legacy_root=legacy.centralWidget().layout()
 action_bar=legacy_root.itemAt(0).layout()
 if action_bar is not None:
  for option in (legacy.recursive,legacy.zip_scan):
   action_bar.removeWidget(option)
  legacy_root.removeWidget(legacy.overwrite)
  options_row=QHBoxLayout()
  options_row.addWidget(legacy.overwrite)
  options_row.addSpacing(20)
  options_row.addWidget(legacy.recursive)
  options_row.addSpacing(20)
  options_row.addWidget(legacy.zip_scan)
  options_row.addStretch(1)
  legacy_root.insertLayout(1,options_row)
 # Keep source/result and preview functional; give them available width.
 for splitter in legacy.findChildren(QSplitter):
  if splitter.count()==2 and splitter.widget(0) is legacy.preview_tabs:
   splitter.setSizes([1100,0])
 if legacy.preview_tabs.count()>2: legacy.preview_tabs.setTabVisible(2,False)
 # Do not replace any LegacyWindow preview widgets with About logo widgets.
 # The About page has its own independent logo panel below.
 from PySide6.QtCore import QUrl
 from PySide6.QtGui import QTextDocument
 import re as _re
 def github_markdown(markdown):
  # Relative Markdown images resolve to the GitHub raw content location.
  base='https://raw.githubusercontent.com/rdsivd/DXFtoQET-2026-27/main/'
  def image(match):
   path=match.group(2).strip()
   if path.startswith(('https://','http://','data:','/')):return match.group(0)
   from urllib.parse import urljoin
   return '!['+match.group(1)+']('+urljoin(base,path)+')'
  return _re.sub(r'!\[([^\]]*)\]\(([^)]+)\)',image,markdown)
 # Qt QTextBrowser does not automatically fetch remote images; load via resource provider.
 from PySide6.QtCore import QObject, Signal, QRunnable, QThreadPool
 from PySide6.QtGui import QImage
 class ImageSignals(QObject):
  ready=Signal(str,bytes)
 image_signals=ImageSignals(about)
 class ImageJob(QRunnable):
  def __init__(self,url):super().__init__();self.url=url
  def run(self):
   try:
    from urllib.request import Request,urlopen
    with urlopen(Request(self.url,headers={'User-Agent':'DXFtoQET-GUI/1.027.8'}),timeout=8) as response:
     data=response.read(5*1024*1024+1)
    if len(data)<=5*1024*1024:image_signals.ready.emit(self.url,data)
   except Exception:pass
 def loaded_image(url,data):
  image=QImage.fromData(data)
  if not image.isNull():
   readme.document().addResource(QTextDocument.ResourceType.ImageResource,QUrl(url),image)
   readme.viewport().update()
 image_signals.ready.connect(loaded_image)
 def render_readme(markdown):
  markdown=github_markdown(markdown)
  readme.setMarkdown(markdown)
  # Scale README images to available viewport width minus 40 px.
  from PySide6.QtGui import QTextImageFormat, QTextCursor
  doc=readme.document(); block=doc.begin()
  while block.isValid():
   it=block.begin()
   while not it.atEnd():
    frag=it.fragment()
    if frag.isValid() and frag.charFormat().isImageFormat():
     fmt=frag.charFormat().toImageFormat(); img=doc.resource(QTextDocument.ResourceType.ImageResource,fmt.name())
     if hasattr(img,'width') and img.width()>0:
      width=max(1,readme.viewport().width()-40);fmt.setWidth(min(width,img.width()));fmt.setHeight(img.height()*min(width,img.width())/img.width())
      cur=QTextCursor(doc);cur.setPosition(frag.position());cur.setPosition(frag.position()+frag.length(),QTextCursor.MoveMode.KeepAnchor);cur.setCharFormat(fmt)
    it+=1
   block=block.next()
  urls=set(_re.findall(r'!\[[^\]]*\]\((https?://[^)]+)\)',markdown))
  for url in urls:
   if url.startswith(('https://raw.githubusercontent.com/','https://github.com/')):
    QThreadPool.globalInstance().start(ImageJob(url))
 if local_readme.is_file():
  try:render_readme(local_readme.read_text(encoding='utf-8'))
  except OSError:pass
 try:signals.ready.disconnect(readme.setMarkdown)
 except (RuntimeError,TypeError):pass
 signals.ready.connect(render_readme)
 # About: embedded GitHub README in Qt WebEngine, with QTextBrowser fallback.
 # Keep the existing text browser and async loader for offline and missing WebEngine.
 try:
  from PySide6.QtWebEngineWidgets import QWebEngineView
  web_readme=QWebEngineView(about)
  web_readme.setObjectName('about_github_webpage')
  web_readme.setMinimumWidth(200)
  splitter.replaceWidget(1,web_readme)
  readme.setParent(about)
  readme.hide()
  def _web_finished(ok):
   if ok:
    web_readme.page().runJavaScript("""(function(){
      var style=document.getElementById('dxfqet-responsive-readme');
      if(!style){style=document.createElement('style');style.id='dxfqet-responsive-readme';document.head.appendChild(style);}
      style.textContent='article img, .markdown-body img {max-width:calc(100% - 40px) !important;height:auto !important;object-fit:contain;margin:20px !important;}';
    })();""")
   else:
    splitter.replaceWidget(1,readme)
    web_readme.hide()
    readme.show()
  web_readme.loadFinished.connect(_web_finished)
  web_readme.setUrl(QUrl(github+'/blob/main/README.md'))
 except (ImportError,RuntimeError) as exc:
  # QTextBrowser remains fully functional when WebEngine is unavailable.
  print('[ABOUT] WebEngine unavailable; using QTextBrowser:',exc)
 # ABOUT_VISIBLE_V102715: create a clean visible panel without splitter.replaceWidget.
 # The earlier replacement sequence could leave the About children invisible.
 from PySide6.QtWidgets import QStackedWidget
 about_visible=QWidget()
 about_visible.setObjectName('about_visible_panel')
 about_layout=QHBoxLayout(about_visible)
 about_layout.setContentsMargins(12,12,12,12)
 about_split=QSplitter(Qt.Orientation.Horizontal,about_visible)
 about_layout.addWidget(about_split,1)
 logo_panel=QWidget()
 logo_box=QVBoxLayout(logo_panel)
 logo_box.setContentsMargins(20,20,20,20)
 logo_view=QLabel()
 logo_view.setAlignment(Qt.AlignmentFlag.AlignCenter)
 logo_file=Path(__file__).resolve().parent/'dxftoqet_logo.png'
 logo_pix=QPixmap(str(logo_file))
 if logo_pix.isNull():
  logo_view.setText('DXF to QET Converter')
 else:
  logo_view.setPixmap(logo_pix.scaled(430,430,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
 logo_box.addWidget(logo_view,1)
 link=QLabel('<a href="'+github+'">GitHub: DXFtoQET-2026-27</a>')
 link.setOpenExternalLinks(True)
 link.setAlignment(Qt.AlignmentFlag.AlignCenter)
 logo_box.addWidget(link)
 about_split.addWidget(logo_panel)
 right_pages=QStackedWidget()
 right_pages.setObjectName('about_readme_stack')
 fallback=QTextBrowser()
 fallback.setObjectName('about_readme_fallback')
 fallback.setOpenExternalLinks(True)
 fallback.setStyleSheet('QTextBrowser {background: white; padding: 20px;}')
 fallback.setHtml('<h2>DXF to QET Converter</h2><p>GitHub README: <a href="'+github+'/blob/main/README.md">Open README on GitHub</a></p><p>Online inhoud wordt geladen...</p>')
 if local_readme.is_file():
  try: fallback.setMarkdown(local_readme.read_text(encoding='utf-8'))
  except OSError: pass
 signals.ready.connect(fallback.setMarkdown)
 right_pages.addWidget(fallback)
 try:
  from PySide6.QtWebEngineWidgets import QWebEngineView
  about_web=QWebEngineView()
  right_pages.addWidget(about_web)
  def on_about_load(ok):
   if ok:
    right_pages.setCurrentWidget(about_web)
    about_web.page().runJavaScript("""(function(){let s=document.createElement('style');s.textContent='.markdown-body img {max-width:calc(100% - 40px) !important;height:auto !important;margin:20px !important;}';document.head.appendChild(s);})();""")
   else:
    right_pages.setCurrentWidget(fallback)
  about_web.loadFinished.connect(on_about_load)
  about_web.setUrl(QUrl(github+'/blob/main/README.md'))
 except (ImportError,RuntimeError):
  pass
 about_split.addWidget(right_pages)
 about_split.setStretchFactor(0,2)
 about_split.setStretchFactor(1,3)
 about_split.setSizes([520,780])
 # Replace only the About page; keep every other stack widget untouched.
 assert stack.widget(7) is about, 'About page index changed unexpectedly'
 stack.removeWidget(about)
 stack.insertWidget(7,about_visible)
 assert stack.count()==8 and stack.widget(7) is about_visible
 # MOVE_QET_PROJECT_VIEWER_V102717: GUI-only move from ELMT to project page.
 # Keep the same ProjectViewer instance and its load_project functionality.
 project_view=legacy.project_viewer
 old_project_tab=legacy.preview_tabs.indexOf(project_view)
 if old_project_tab>=0:
  legacy.preview_tabs.removeTab(old_project_tab)
 project_host=window.dxf.parentWidget()
 if not isinstance(project_host,QSplitter):
  raise RuntimeError('Expected DXF project preview inside QSplitter; refusing to move viewer')
 project_index=project_host.indexOf(window.dxf)
 if project_index<0:
  raise RuntimeError('DXF project preview not found in its splitter')
 project_tabs=QTabWidget()
 project_tabs.setObjectName('project_preview_tabs')
 project_host.replaceWidget(project_index,project_tabs)
 project_tabs.addTab(window.dxf,'DXF preview')
 project_tabs.addTab(project_view,'QET project viewer')
 project_tabs.setCurrentWidget(window.dxf)
 # Preserve the existing project load callback, but select its new tab/page.
 original_show_qet_project=legacy.show_qet_project
 def show_project_in_new_location(path):
  original_show_qet_project(path)
  project_tabs.setCurrentWidget(project_view)
  stack.setCurrentIndex(2)
 legacy.show_qet_project=show_project_in_new_location
 # PROJECT_LAYOUT_V102718: use existing controls and viewers in 3 columns.
 from PySide6.QtWidgets import QComboBox, QCheckBox
 old_project=stack.widget(2)
 new_project=QWidget()
 new_project.setObjectName('dxf_to_qet_project_layout')
 pl=QVBoxLayout(new_project)
 pl.setContentsMargins(12,8,12,8)
 pl.setSpacing(7)
 # Block display control remains connected to its original callback.
 display_mode=next((w for w in old_project.findChildren(QComboBox)
                    if w.findText('Conversion mode')>=0),None)
 if display_mode is not None:
  mode_row=QHBoxLayout();mode_row.addWidget(QLabel('Block display:'))
  mode_row.addWidget(display_mode);mode_row.addStretch(1);pl.addLayout(mode_row)
 # Existing title-block, column, row and header controls.
 title_bar=window.project_titleblock_combo.parentWidget()
 if title_bar is not None:
  pl.addWidget(title_bar)
 action_names=('Add DXF files','Add folder','Remove selection','Clear list',
               'Convert to QET projects','Analyze frames and layers')
 action_buttons=[]
 for name in action_names:
  matches=[b for b in old_project.findChildren(QPushButton) if b.text()==name]
  if not matches:raise RuntimeError('Project action missing: '+name)
  action_buttons.append(matches[-1])
 actions=QHBoxLayout()
 for button in action_buttons:
  button.show();actions.addWidget(button,1)
 pl.addLayout(actions)
 opts=QHBoxLayout()
 for name in ('overwrite','subfolders','zip_sources'):
  cb=getattr(window,'project_'+name+'_v092')
  cb.show();opts.addWidget(cb)
 opts.addStretch(1);pl.addLayout(opts)
 # Left = active converter source list; center = preview; right = QET output.
 columns=QSplitter(Qt.Orientation.Horizontal)
 source_pane=QWidget();sl=QVBoxLayout(source_pane);sl.setContentsMargins(0,0,0,0)
 sl.addWidget(QLabel('DXF project source files'))
 project_sources=legacy.project_files
 project_sources.setMaximumHeight(16777215)
 project_sources.show();sl.addWidget(project_sources,1)
 columns.addWidget(source_pane)
 center_pane=QWidget();clay=QVBoxLayout(center_pane);clay.setContentsMargins(0,0,0,0)
 clay.addWidget(QLabel('Preview selected DXF or QET project'))
 project_tabs.setParent(center_pane)
 project_tabs.setMinimumHeight(260)
 # Keep the existing QET output preview and its load() callback accessible.
 # Keep the legacy QET output view object intact, but do not add a redundant tab.
 clay.addWidget(project_tabs,1)
 columns.addWidget(center_pane)
 output_pane=QWidget();ol=QVBoxLayout(output_pane);ol.setContentsMargins(0,0,0,0)
 ol.addWidget(QLabel('QET project output files'))
 outputs=window.project_output_v091
 outputs.setMaximumHeight(16777215)
 outputs.show();ol.addWidget(outputs,1)
 columns.addWidget(output_pane)
 columns.setStretchFactor(0,1);columns.setStretchFactor(1,3);columns.setStretchFactor(2,1)
 columns.setSizes([260,780,260])
 pl.addWidget(columns,1)
 # Existing source and output preview handlers remain connected.
 project_sources.itemClicked.connect(lambda item:project_tabs.setCurrentWidget(window.dxf))
 def show_selected_qet_in_project_viewer(item,previous=None):
  if item is None:return
  from pathlib import Path
  path=item.data(Qt.ItemDataRole.UserRole) or item.text()
  if not path or not Path(str(path)).is_file():return
  try:
   project_view.load_project(str(path))
   project_tabs.setCurrentWidget(project_view)
  except Exception as exc:
   window.statusBar().showMessage('QET project viewer: '+str(exc))
 outputs.currentItemChanged.connect(show_selected_qet_in_project_viewer)

 # Keep frame-block configuration accessible without disturbing conversion logic.
 frame=legacy.frame_block_names
 frame_row=QHBoxLayout();frame_row.addWidget(QLabel('Frame block names:'))
 frame_row.addWidget(frame,1);pl.addLayout(frame_row)
 stack.removeWidget(old_project)
 stack.insertWidget(2,new_project)
 assert stack.count()==8 and stack.widget(2) is new_project
 # SETTINGS_LAYOUT_V102720: reorganize existing controls, never duplicate data fields.
 from PySide6.QtWidgets import QGroupBox,QFormLayout,QScrollArea,QLineEdit
 old_settings=stack.widget(0)
 settings_new=QWidget()
 settings_new.setObjectName('settings_layout_v102720')
 settings_outer=QVBoxLayout(settings_new)
 settings_outer.setContentsMargins(12,8,12,8)
 settings_scroll=QScrollArea()
 settings_scroll.setWidgetResizable(True)
 settings_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
 settings_outer.addWidget(settings_scroll,1)
 settings_body=QWidget()
 settings_scroll.setWidget(settings_body)
 sb=QVBoxLayout(settings_body)
 sb.setContentsMargins(6,6,12,12)
 sb.setSpacing(10)
 sb.addWidget(QLabel('De bestaande converterinstellingen blijven behouden.'))
 sb.addWidget(QLabel('Deze GUI-shell wijzigt geen project- of ELMT-conversiecode.'))
 # Predefined title blocks: keep both existing edit fields and Browse handlers.
 title_group=next((g for g in old_settings.findChildren(QGroupBox)
                   if g.title()=='Predefined title blocks'),None)
 if title_group is None:raise RuntimeError('Predefined title blocks group not found')
 title_group.setMinimumHeight(92)
 sb.addWidget(title_group)
 # Match the title-block two-row visual for collection directories.
 collection_group=QGroupBox('QET element collections')
 collection_form=QFormLayout(collection_group)
 collection_form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
 collection_form.setHorizontalSpacing(12)
 collection_form.setVerticalSpacing(8)
 for label,field in (('User collection directory',legacy.user_collection),
                     ('Company collection directory',legacy.company_collection)):
  row=QWidget();row_layout=QHBoxLayout(row)
  row_layout.setContentsMargins(0,0,0,0)
  row_layout.setSpacing(8)
  row_layout.addWidget(field,1)
  browse=QPushButton('Browse...')
  browse.clicked.connect(lambda checked=False,target=field:legacy.choose_collection(target))
  row_layout.addWidget(browse)
  collection_form.addRow(label,row)
 sb.addWidget(collection_group)
 conversion_group=QGroupBox('Conversion settings')
 conversion_layout=QVBoxLayout(conversion_group)
 conversion_layout.setSpacing(8)
 output_row=QHBoxLayout();output_row.setSpacing(8)
 output_row.addWidget(QLabel('Output directory'))
 output_row.addWidget(legacy.output,1)
 browse_output=QPushButton('Browse')
 browse_output.clicked.connect(legacy.select_output)
 output_row.addWidget(browse_output)
 open_output=QPushButton('Open output folder')
 open_output.clicked.connect(legacy.open_output_folder)
 output_row.addWidget(open_output)
 conversion_layout.addLayout(output_row)
 scale_row=QHBoxLayout();scale_row.addWidget(QLabel('Scale'))
 scale_row.addWidget(legacy.scale_value)
 scale_row.addStretch(1)
 conversion_layout.addLayout(scale_row)
 style_group=next((g for g in old_settings.findChildren(QGroupBox)
                  if g.title()=='QET line style per block depth'),None)
 if style_group is None:
  style_group=next((g for g in old_settings.findChildren(QGroupBox)
                    if g.title()=='QET line style per block depth'),None)
 if style_group is None:raise RuntimeError('QET line style group not found')
 conversion_layout.addWidget(style_group)
 cad_row=QHBoxLayout();cad_row.setSpacing(8)
 cad_row.addWidget(QLabel('DXF application (optional)'))
 cad_row.addWidget(legacy.dxf_application,1)
 cad_browse=QPushButton('Browse application')
 cad_browse.clicked.connect(legacy.browse_dxf_application)
 cad_row.addWidget(cad_browse)
 conversion_layout.addLayout(cad_row)
 sb.addWidget(conversion_group)
 actions=QHBoxLayout()
 save=QPushButton('Save settings');save.clicked.connect(legacy.save_settings)
 cancel=QPushButton('Cancel changes');cancel.clicked.connect(legacy.cancel_settings)
 actions.addWidget(save);actions.addWidget(cancel)
 sb.addLayout(actions)
 sb.addStretch(1)
 # SETTINGS_VERTICAL_ALIGNMENT_V102721: give group titles their own vertical space.
 for group in (title_group,collection_group,conversion_group,style_group):
  group.setStyleSheet('QGroupBox { margin-top: 16px; padding-top: 6px; } '
                      'QGroupBox::title { subcontrol-origin: margin; '
                      'subcontrol-position: top left; left: 10px; padding: 0 5px; }')
  group_layout=group.layout()
  if group_layout is not None:
   group_layout.setContentsMargins(10,20,10,10)
   group_layout.setSpacing(8)
 for form in (title_group.layout(),collection_form):
  if isinstance(form,QFormLayout):
   form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
   form.setFormAlignment(Qt.AlignmentFlag.AlignTop)
   form.setHorizontalSpacing(12)
   form.setVerticalSpacing(8)
 # Labels align with the center of their corresponding input controls.
 for label in settings_new.findChildren(QLabel):
  label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
 for field in (legacy.user_collection,legacy.company_collection,legacy.output,
               legacy.dxf_application):
  field.setMinimumHeight(26)
 for row in (title_group,collection_group):
  row.setMinimumHeight(110)
 sb.setSpacing(12)
 stack.removeWidget(old_settings)
 stack.insertWidget(0,settings_new)
 assert stack.count()==8 and stack.widget(0) is settings_new
 labels=['Settings','DXF to ELMT conversion','DXF to QET conversion','DXF block Inspector','QET ELMT collections','QET Title blocks','Log','About']
 indices=[0,1,2,4,5,3,6,7]
 buttons=[]
 for title,idx in zip(labels,indices):
  btn=QPushButton(title);btn.setCheckable(True);btn.setMinimumHeight(42);nav.addWidget(btn)
  btn.clicked.connect(lambda checked=False,i=idx:stack.setCurrentIndex(i))
  buttons.append(btn)
 def refresh(index):
  for btn,i in zip(buttons,indices):
   active=i==index;btn.setChecked(active)
   btn.setStyleSheet('QPushButton:checked {background:#16804a;color:white;border:3px solid #a4e6b9;font-weight:bold;}')
 stack.currentChanged.connect(refresh)
 stack.setCurrentIndex(1);refresh(1)
 window.resize(1600,940)
