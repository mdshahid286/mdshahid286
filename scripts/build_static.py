"""Generate project artwork and editorial panels (no third-party dependencies)."""
from update import *
PROJECTS=[('skillflux','SkillFlux','Career development platform','AI · Learning · Full stack','01',C),('pharma','PharmaIntelliX','Pharmaceutical data analysis','Python · Data science','02',G),('course','Course-craft','Course creation and learning tools','JavaScript · Education','03',C),('fridge','Smart Fridge','Intelligent fridge management','JavaScript · Smart systems','04',G),('shafra','Shafra','Habit tracking application','React · Firebase','05',C),('dnax','DNAX','Python project','Python · Exploration','06',G)]
for file,name,desc,tags,num,accent in PROJECTS:
    s=rect(0,0,320,150,BG,'none',0)+rect(1,1,318,148,'#fbf7f0')+f'<path d="M190 149 Q247 88 319 106 V149Z" fill="{accent}" opacity=".10"/><path d="M234 149 Q280 119 319 122 V149Z" fill="{accent}" opacity=".15"/>'+text(16,23,'PROJECT / '+num,10,accent,700) +f'<path d="M292 13h11v11m0-11-14 14" fill="none" stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>' +text(16,52,name,22,INK,700,True)+text(16,76,desc,12,MUT)+rect(16,96,286,27,'#efe8dc','none',10)+text(27,114,tags,12,INK)
    svg(file+'.svg',320,150,s,name+' — '+desc+' — '+tags)
svg('projects-heading.svg',1000,55,rect(0,0,1000,55,BG,'none',0)+header('Featured Projects','SELECTED WORK / 01–06'),'Featured projects')
s=rect(0,0,1000,155,BG,'none',0)+header('Tech Stack & Tools','ENGINEERING TOOLKIT')
for i,(title,items) in enumerate([('Languages',['Python · Java','JavaScript']),('Full-stack',['React · Node.js','MongoDB · Firebase']),('AI / ML / Data',['LangChain · OpenAI API','Data analysis']),('Tools & Methods',['Git · GitHub','MERN · API integration'])]):
    x=20+i*243;s+=rect(x,60,232,84,'#fbf7f0')+text(x+12,82,title,15,INK,700,True)+text(x+12,105,items[0],12,MUT)+text(x+12,124,items[1],12,MUT)
svg('stack.svg',1000,155,s,'Technology stack: Python, Java, JavaScript, React, Node.js, MongoDB, Firebase, LangChain, OpenAI API, Git and GitHub')
s=rect(0,0,1000,210,BG,'none',0)+f'<circle cx="143" cy="100" r="29" fill="#dba477" opacity=".8"/><path d="M0 153 Q120 105 230 137 T500 119 T740 145 T1000 119 V210H0Z" fill="#c8c8ad"/><path d="M0 163 Q120 122 230 171 T450 151 T660 165 T1000 154 V210H0Z" fill="#8e9c7e"/><path d="M0 192 Q150 151 310 193 T560 178 T800 193 T1000 170 V210H0Z" fill="#52694f"/>'
for x,y,k in [(18,185,1),(48,195,.7),(81,180,1.2),(921,188,1.15),(960,194,.8),(985,185,1.1)]:
    s+=f'<path d="M{x} {y-55*k}l{-17*k} {28*k}h{8*k}l{-14*k} {17*k}h{14*k}l{-12*k} {13*k}h{42*k}l{-12*k} {-13*k}h{14*k}l{-14*k} {-17*k}h{8*k}Z" fill="#344d39"/>'
s+=rect(285,14,680,113,'#fbf7f0',BORDER,16)+text(625,51,'Build thoughtfully. Engineer intelligently.',24,INK,700,True,anchor='middle')+text(625,84,'Turn ideas into useful systems.',22,INK,400,True,anchor='middle')+text(625,108,'BUILD  /  LEARN  /  EXPERIMENT  /  DEPLOY',10,C,700,anchor='middle')
svg('footer.svg',1000,210,s,'Build thoughtfully. Engineer intelligently. Turn ideas into useful systems.')
