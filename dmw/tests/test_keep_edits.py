"""B-03 test (13 Dec 2026): Saad edits the Desktop deck; six run steps; his edits survive, lock and slide-count cases go to -run.
Run: python3 dmw/tests/test_keep_edits.py"""
import os, sys, subprocess, shutil, glob, copy
from pptx import Presentation
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T=f'{R}/dmw/templates/DMW Template v2 - EN.pptx'
def news(P): return [sh for sh in P.slides[0].shapes if sh.name=='s1.news'][0].table
def set_cell(c, texts):
    tf=c.text_frame; ps=tf.paragraphs
    while len(ps)<len(texts): ps[-1]._p.addnext(copy.deepcopy(ps[-1]._p)); ps=tf.paragraphs
    for p in ps[len(texts):]: p._p.getparent().remove(p._p)
    for p,t in zip(tf.paragraphs,texts):
        rs=p.runs
        if not rs: p.add_run().text=t; continue
        rs[0].text=t
        for r in rs[1:]: r._r.getparent().remove(r._r)
def build(path, econ, corp, fig):
    P=Presentation(T); t=news(P); set_cell(t.cell(6,0),econ); set_cell(t.cell(10,0),corp); set_cell(t.cell(1,0),[fig])
    for sl in P.slides:                                  # the template's "[Source 1 - paste]" blanks: only approved sources are delivered (B4.8)
        for sh in sl.shapes:
            for r in (sh.table.rows if sh.has_table else ()):
                for c in r.cells:
                    if c.text.startswith('Source: ['): set_cell(c,['Source: Tadawul'])
    P.save(path)
def show(path):
    t=news(Presentation(path)); return [[p.text for p in t.cell(r,0).text_frame.paragraphs] for r in (1,6,10)]
import tempfile; os.chdir(tempfile.mkdtemp()); D='desk'; os.makedirs(D,exist_ok=True); os.makedirs('w',exist_ok=True)
def copyrun(en):
    import time; time.sleep(1.1)
    shutil.copy(en,'w/ar.pptx')   # AR stand-in
    r=subprocess.run([sys.executable,f'{R}/dmw/output/desktop_copies.py','2026-12-14',en,'w/ar.pptx','--desktop',D],capture_output=True,text=True, encoding='utf-8', errors='replace')
    print(r.stdout.strip()); return r.returncode
N='ANB Daily Market Watch - EN - 20261214.pptx'
# step 1 (9:35): run copy, no edits
build('w/en.pptx',['Econ A','Econ B'],['Corp 1','Corp 2'],'fig 1'); copyrun('w/en.pptx')
# Saad edits Desktop: reword Econ B, delete Corp 2, change figure cell
P=Presentation(f'{D}/{N}'); t=news(P); set_cell(t.cell(6,0),['Econ A','Econ B (Saad)']); set_cell(t.cell(10,0),['Corp 1']); set_cell(t.cell(1,0),['fig SAAD']); P.save(f'{D}/{N}')
# step 2 (10:00): run adds Econ C, figure updated
build('w/en.pptx',['Econ A','Econ B','Econ C'],['Corp 1','Corp 2'],'fig 2'); copyrun('w/en.pptx')
s2=show(f'{D}/{N}'); print('after step 2', s2)
assert s2==[['fig SAAD'],['Econ A','Econ B (Saad)','Econ C'],['Corp 1']], s2
# step 3: run adds Corp 3; his edits must survive a second rebuild
build('w/en.pptx',['Econ A','Econ B','Econ C'],['Corp 1','Corp 2','Corp 3'],'fig 3'); copyrun('w/en.pptx')
s3=show(f'{D}/{N}'); print('after step 3', s3)
assert s3==[['fig SAAD'],['Econ A','Econ B (Saad)','Econ C'],['Corp 1','Corp 3']], s3
# step 4: Saad has it open (lock file) -> -run beside
open(f'{D}/~${N}','w', encoding='utf-8').close()
build('w/en.pptx',['Econ A','Econ B','Econ C','Econ D'],['Corp 1','Corp 2','Corp 3'],'fig 4'); rc=copyrun('w/en.pptx')
assert os.path.exists(f'{D}/ANB Daily Market Watch - EN run copy - 20261214.pptx'); assert show(f'{D}/{N}')==s3
# step 5: closed -> merged onto his file, -run archived
os.remove(f'{D}/~${N}')
build('w/en.pptx',['Econ A','Econ B','Econ C','Econ D'],['Corp 1','Corp 2','Corp 3'],'fig 5'); copyrun('w/en.pptx')
s5=show(f'{D}/{N}'); print('after step 5', s5)
assert s5==[['fig SAAD'],['Econ A','Econ B (Saad)','Econ C','Econ D'],['Corp 1','Corp 3']], s5
assert not glob.glob(f'{D}/* run copy - *.pptx')
# step 6: Saad adds a slide -> cannot merge -> -run
P=Presentation(f'{D}/{N}'); P.slides.add_slide(P.slide_layouts[0]); P.save(f'{D}/{N}')
build('w/en.pptx',['Econ A'],['Corp 1'],'fig 6'); copyrun('w/en.pptx')
assert os.path.exists(f'{D}/ANB Daily Market Watch - EN run copy - 20261214.pptx')
print('archive:', sorted(os.listdir(f'{D}/Archive/2026-12-14')))
print('ALL PASS')
