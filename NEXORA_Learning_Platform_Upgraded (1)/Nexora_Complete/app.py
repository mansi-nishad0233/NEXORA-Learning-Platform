import os, sqlite3, requests, re
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
load_dotenv()
app=Flask(__name__); app.secret_key=os.getenv('SECRET_KEY','change-this-secret-before-deployment'); app.config['MAX_CONTENT_LENGTH']=5*1024*1024
DB=os.getenv('DATABASE_PATH','nexora.db')
def conn():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
COURSES=[
('Python Programming','Programming','Beginner','6 weeks','Python fundamentals, OOP, files, APIs and automation.','https://images.unsplash.com/photo-1526379095098-d400fd0bf935?w=900','Python syntax, data types, loops, functions, OOP, files, APIs','Build an expense tracker and weather API app.','https://docs.python.org/3/tutorial/','https://www.kaggle.com/learn/python'),
('Java Development','Programming','Beginner','8 weeks','Core Java, object-oriented programming and application development.','https://images.unsplash.com/photo-1515879218367-8466d910aaa4?w=900','OOP, collections, exceptions, generics, JDBC, testing','Build a library management system.','https://dev.java/learn/','https://www.w3schools.com/java/'),
('C++ Programming','Programming','Beginner','7 weeks','Modern C++, OOP, STL and memory fundamentals.','https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=900','Syntax, pointers, OOP, STL, templates','Build an inventory manager.','https://www.learncpp.com/','https://www.freecodecamp.org/news/learn-cpp/'),
('Data Structures & Algorithms','Programming','Intermediate','10 weeks','Develop problem-solving skills and algorithmic thinking.','https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=900','Arrays, strings, stacks, queues, linked lists, trees, sorting, Big-O','Solve 50 curated coding problems.','https://visualgo.net/','https://neetcode.io/roadmap'),
('Full Stack Web Development','Web Development','Beginner','12 weeks','Build responsive websites, backend services and database-driven apps.','https://images.unsplash.com/photo-1498050108023-c5249f4df085?w=900','HTML, CSS, JavaScript, Flask, REST APIs, SQL, deployment','Deploy a full-stack task manager.','https://developer.mozilla.org/','https://www.freecodecamp.org/learn/'),
('React & Modern Frontend','Web Development','Intermediate','7 weeks','Build modern component-based frontend applications.','https://images.unsplash.com/photo-1633356122544-f134324a6cee?w=900','ES6, components, props, state, hooks, routing, API integration','Build a searchable product dashboard.','https://react.dev/learn','https://www.frontendmentor.io/'),
('Node.js & Backend APIs','Web Development','Intermediate','7 weeks','Build backend services and REST APIs with JavaScript.','https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=900','Node, Express, REST, middleware, auth, testing','Build an authenticated task API.','https://nodejs.org/en/learn','https://developer.mozilla.org/en-US/docs/Learn/Server-side'),
('SQL & Database Design','Data & Analytics','Beginner','5 weeks','Query, model and manage relational data.','https://images.unsplash.com/photo-1544383835-bda2bc66a55d?w=900','SELECT, joins, grouping, subqueries, normalization, indexes','Design a sales database and reports.','https://www.postgresql.org/docs/current/tutorial.html','https://sqlbolt.com/'),
('Excel for Data Analysis','Data & Analytics','Beginner','4 weeks','Use spreadsheets to clean, analyze and communicate data.','https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=900','Formulas, lookup, pivot tables, charts, Power Query','Create a monthly sales report.','https://support.microsoft.com/excel','https://www.youtube.com/results?search_query=excel+data+analysis+course'),
('Power BI & Business Intelligence','Data & Analytics','Intermediate','8 weeks','Turn raw data into dashboards and business insights.','https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=900','Power Query, modelling, DAX, visualization, storytelling','Build a sales and customer dashboard.','https://learn.microsoft.com/power-bi/','https://learn.microsoft.com/training/powerplatform/power-bi/'),
('Python for Data Science','Data & Analytics','Intermediate','9 weeks','Explore, clean and interpret datasets using Python.','https://images.unsplash.com/photo-1555949963-ff9fe0c870eb?w=900','NumPy, pandas, cleaning, Matplotlib, statistics','Analyze a public dataset.','https://pandas.pydata.org/docs/','https://www.kaggle.com/learn'),
('Product Analytics','Data & Analytics','Intermediate','5 weeks','Understand funnels, retention and product metrics.','https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=900','Funnels, cohorts, retention, events, metrics','Analyze a product funnel.','https://mode.com/sql-tutorial/','https://amplitude.com/academy'),
('Machine Learning Foundations','AI & Machine Learning','Advanced','10 weeks','Understand ML workflows, evaluation and responsible AI.','https://images.unsplash.com/photo-1677442136019-21780ecad995?w=900','Regression, classification, validation, metrics, features','Train and evaluate a model.','https://scikit-learn.org/stable/user_guide.html','https://www.kaggle.com/learn/intro-to-machine-learning'),
('Generative AI & Prompt Engineering','AI & Machine Learning','Intermediate','4 weeks','Design useful and reliable LLM-powered workflows.','https://images.unsplash.com/photo-1676299081847-824916de030a?w=900','LLMs, prompts, structured output, embeddings, RAG, evaluation','Build a study assistant.','https://ai.google.dev/gemini-api/docs','https://www.deeplearning.ai/short-courses/'),
('AI Application Development','AI & Machine Learning','Advanced','8 weeks','Integrate model APIs into practical applications.','https://images.unsplash.com/photo-1485827404703-89b55fcc595e?w=900','API integration, prompt design, function calls, evaluation, safety','Build an AI-powered knowledge assistant.','https://ai.google.dev/gemini-api/docs','https://huggingface.co/learn'),
('Cloud Computing with AWS','Cloud & DevOps','Beginner','5 weeks','Learn cloud concepts, core AWS services and security.','https://images.unsplash.com/photo-1451187580459-43490279aaa?w=900','EC2, S3, IAM, VPC, billing, architecture','Deploy a static website.','https://skillbuilder.aws/','https://aws.amazon.com/training/'),
('Docker & Containers','Cloud & DevOps','Intermediate','4 weeks','Package apps and understand container workflows.','https://images.unsplash.com/photo-1667372393119-3d4c48d07fc9?w=900','Images, containers, volumes, networks, compose','Containerize a Flask application.','https://docs.docker.com/get-started/','https://roadmap.sh/devops'),
('Kubernetes Fundamentals','Cloud & DevOps','Advanced','6 weeks','Understand orchestration, deployments and services.','https://images.unsplash.com/photo-1667372393119-3d4c48d07fc9?w=900','Pods, deployments, services, config maps, Helm','Deploy a multi-service demo app.','https://kubernetes.io/docs/tutorials/','https://www.cncf.io/training/'),
('Cybersecurity Essentials','Cybersecurity','Beginner','6 weeks','Learn defensive security and secure development basics.','https://images.unsplash.com/photo-1550751827-4bd374c3f58b?w=900','CIA triad, networking, access control, web risks, secure coding','Threat-model a demo web app.','https://owasp.org/www-project-top-ten/','https://portswigger.net/web-security'),
('Linux & Networking','IT Foundations','Beginner','4 weeks','Build command-line, operating system and networking foundations.','https://images.unsplash.com/photo-1629654297299-c8506221ca97?w=900','Shell, permissions, processes, DNS, HTTP, TCP/IP','Create a troubleshooting runbook.','https://linuxjourney.com/','https://skillsforall.com/'),
('Git, GitHub & Collaboration','Tools & Workflow','Beginner','2 weeks','Use version control and collaborate on software projects.','https://images.unsplash.com/photo-1556075798-4825dfaaf498?w=900','Repositories, commits, branches, pull requests, issues','Publish a documented project repo.','https://docs.github.com/en/get-started','https://skills.github.com/'),
('UI/UX Design Fundamentals','Design','Beginner','5 weeks','Design accessible, user-centred digital experiences.','https://images.unsplash.com/photo-1586717791821-3f44a563fa4c?w=900','Research, user flows, wireframes, hierarchy, prototyping','Create a clickable app prototype.','https://www.nngroup.com/articles/','https://www.figma.com/resource-library/'),
('Software Testing & QA','Quality Engineering','Intermediate','6 weeks','Build quality through test design and automation basics.','https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=900','Test plans, bug reports, API testing, pytest, automation','Write automated tests for a Flask app.','https://docs.pytest.org/','https://learning.postman.com/'),
('System Design','Software Engineering','Advanced','6 weeks','Develop system thinking for scalable software.','https://images.unsplash.com/photo-1553877522-43269d4ea984?w=900','Requirements, APIs, caching, queues, databases, trade-offs','Design a URL shortener.','https://github.com/donnemartin/system-design-primer','https://roadmap.sh/system-design')]
CHALLENGES=[(1,'Python','Easy','Reverse a string','Given s = "nexora", write an expression that reverses it.','s[::-1]','Use a negative slice step.'),(2,'Python','Easy','Find the largest number','Given nums = [4, 9, 2, 7], return the largest value.','max(nums)','Python has a built-in function.'),(3,'SQL','Easy','Filter active users',"Select all columns from users where status is 'Active'.","select * from users where status='active'",'Use SELECT, FROM and WHERE.'),(4,'JavaScript','Easy','Array length','Given const tools = ["git", "docker", "linux"], return its length.','tools.length','Arrays have a length property.')]
JOBS=[(1,'Junior Python Developer','Example listing · BrightLayer','Remote · India','0–2 years','Python, Flask, SQL'),(2,'Data Analyst','Example listing · Northstar','Noida, India','0–2 years','SQL, Excel, Power BI'),(3,'Frontend Developer Intern','Example listing · PixelCraft','Delhi NCR','Fresher','HTML, CSS, JavaScript, React'),(4,'Cloud Support Associate','Example listing · CloudBridge','Remote · India','1–3 years','Linux, Networking, AWS'),(5,'QA Automation Engineer','Example listing · QualityWorks','Bengaluru','1–3 years','Testing, Python, Selenium')]
def init_db():
    c=conn(); c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT,email TEXT UNIQUE,password TEXT,github TEXT DEFAULT '',bio TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS courses(id INTEGER PRIMARY KEY,title TEXT UNIQUE,category TEXT,level TEXT,duration TEXT,description TEXT,image TEXT,topics TEXT,project TEXT,docs TEXT,resource TEXT);
    CREATE TABLE IF NOT EXISTS enrollments(id INTEGER PRIMARY KEY,user_id INTEGER,course_id INTEGER,progress INTEGER DEFAULT 0,UNIQUE(user_id,course_id));
    CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY,user_id INTEGER,title TEXT,due_date TEXT,done INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS skills(id INTEGER PRIMARY KEY,user_id INTEGER,skill TEXT,level TEXT,UNIQUE(user_id,skill));
    CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY,user_id INTEGER,title TEXT,body TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY,post_id INTEGER,user_id INTEGER,body TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS saved_jobs(id INTEGER PRIMARY KEY,user_id INTEGER,job_id INTEGER,UNIQUE(user_id,job_id));
    CREATE TABLE IF NOT EXISTS submissions(id INTEGER PRIMARY KEY,user_id INTEGER,challenge_id INTEGER,answer TEXT,correct INTEGER);
    CREATE TABLE IF NOT EXISTS certificates(id INTEGER PRIMARY KEY,user_id INTEGER,course_id INTEGER,issued_at TEXT DEFAULT CURRENT_TIMESTAMP,UNIQUE(user_id,course_id));
    CREATE TABLE IF NOT EXISTS lesson_progress(id INTEGER PRIMARY KEY,user_id INTEGER,course_id INTEGER,lesson_index INTEGER,completed_at TEXT DEFAULT CURRENT_TIMESTAMP,UNIQUE(user_id,course_id,lesson_index));''')
    for x in COURSES: c.execute('INSERT OR IGNORE INTO courses(title,category,level,duration,description,image,topics,project,docs,resource) VALUES(?,?,?,?,?,?,?,?,?,?)',x)
    c.commit(); c.close()
init_db()
def current_user():
    if not session.get('uid'): return None
    c=conn(); u=c.execute('SELECT id,name,email,github,bio FROM users WHERE id=?',(session['uid'],)).fetchone(); c.close(); return u
def login_required(f):
    @wraps(f)
    def w(*a,**k):
        if not current_user(): return redirect(url_for('login'))
        return f(*a,**k)
    return w
def ask_gemini(prompt,system='You are Nexora AI, a practical IT learning and career coach.'):
    key=os.getenv('GEMINI_API_KEY','').strip(); model=os.getenv('GEMINI_MODEL','gemini-2.5-flash').strip()
    if not key: return None,'Gemini API key is missing. Add GEMINI_API_KEY to .env and restart Nexora.'
    try:
        r=requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',headers={'Content-Type':'application/json','x-goog-api-key':key},json={'system_instruction':{'parts':[{'text':system}]},'contents':[{'parts':[{'text':prompt}]}],'generationConfig':{'temperature':0.45,'maxOutputTokens':1600}},timeout=45)
        if not r.ok: return None,f'Gemini API returned {r.status_code}. Check API key, model and quota.'
        return ''.join(p.get('text','') for p in r.json()['candidates'][0]['content']['parts']),None
    except Exception: return None,'Could not connect to Gemini. Check internet and try again.'
@app.context_processor
def inject(): return {'current_user':current_user()}
@app.route('/')
def home():
    c=conn(); courses=c.execute('SELECT * FROM courses ORDER BY id LIMIT 6').fetchall(); total=c.execute('SELECT COUNT(*) FROM courses').fetchone()[0]; c.close(); return render_template('home.html',courses=courses,total=total)
@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        name=request.form['name'].strip(); email=request.form['email'].lower().strip(); password=request.form['password']
        if len(name)<2 or len(password)<8: flash('Use your name and a password of at least 8 characters.','danger')
        else:
            try:
                c=conn(); c.execute('INSERT INTO users(name,email,password) VALUES(?,?,?)',(name,email,generate_password_hash(password))); c.commit(); uid=c.execute('SELECT id FROM users WHERE email=?',(email,)).fetchone()['id']; c.close(); session.clear(); session['uid']=uid; return redirect(url_for('dashboard'))
            except sqlite3.IntegrityError: flash('This email is already registered.','danger')
    return render_template('auth.html',mode='register')
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        c=conn(); u=c.execute('SELECT * FROM users WHERE email=?',(request.form['email'].lower().strip(),)).fetchone(); c.close()
        if u and check_password_hash(u['password'],request.form['password']): session.clear(); session['uid']=u['id']; return redirect(url_for('dashboard'))
        flash('Incorrect email or password.','danger')
    return render_template('auth.html',mode='login')
@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('home'))
@app.route('/dashboard')
@login_required
def dashboard():
    u=current_user(); c=conn(); courses=c.execute('SELECT courses.*,enrollments.progress FROM enrollments JOIN courses ON courses.id=enrollments.course_id WHERE enrollments.user_id=?',(u['id'],)).fetchall(); tasks=c.execute('SELECT * FROM tasks WHERE user_id=? ORDER BY done,due_date',(u['id'],)).fetchall(); skills=c.execute('SELECT * FROM skills WHERE user_id=?',(u['id'],)).fetchall(); c.close(); avg=round(sum(x['progress'] for x in courses)/len(courses)) if courses else 0; return render_template('dashboard.html',u=u,courses=courses,tasks=tasks,skills=skills,avg=avg)
@app.route('/courses')
def courses():
    q=request.args.get('q','').strip(); cat=request.args.get('category','All'); level=request.args.get('level','All'); c=conn(); sql='SELECT * FROM courses WHERE 1=1'; args=[]
    if q: sql+=' AND (title LIKE ? OR description LIKE ? OR category LIKE ?)'; args += [f'%{q}%']*3
    if cat!='All': sql+=' AND category=?'; args.append(cat)
    if level!='All': sql+=' AND level=?'; args.append(level)
    rows=c.execute(sql+' ORDER BY title',args).fetchall(); cats=[x['category'] for x in c.execute('SELECT DISTINCT category FROM courses ORDER BY category')]; c.close(); return render_template('courses.html',courses=rows,categories=cats,q=q,category=cat,level=level)
@app.route('/course/<int:cid>')
def course(cid):
    c=conn(); x=c.execute('SELECT * FROM courses WHERE id=?',(cid,)).fetchone(); enrolled=False
    if x and current_user(): enrolled=bool(c.execute('SELECT id FROM enrollments WHERE user_id=? AND course_id=?',(current_user()['id'],cid)).fetchone())
    c.close()
    if not x: return 'Course not found',404
    modules=[part.strip() for part in (x['topics'] or '').split(',') if part.strip()]
    return render_template('course.html',course=x,enrolled=enrolled,modules=modules)


def build_lesson(course, topic, index, total):
    """Create a structured, beginner-friendly study lesson for a course module."""
    title = topic.strip().title()
    course_title = course['title']
    special = {
      'API Integration': {
        'intro': 'Learn how an application sends a request to an AI model API and safely uses the response.',
        'objectives': ['Explain what an API and endpoint are.','Understand request headers, JSON body and response.','Keep API keys on the server, never in browser JavaScript.'],
        'sections': [('1. What is an API?', ['An API (Application Programming Interface) is a defined way for two software systems to communicate. Your Flask app can send a question to a model provider and receive generated text in return.','Think of it like a restaurant: your app is the customer, the API is the waiter, and the AI model is the kitchen.']),('2. The request-response cycle', ['A client sends an HTTP request to an endpoint. The request may include an API key in a header and data in JSON. The server validates it and returns an HTTP status code plus a response body.','A 200 status usually means success. A 400-level status often indicates a request or authentication problem; a 500-level status indicates a server-side problem.']),('3. Safe integration', ['Store the key in an environment variable such as GEMINI_API_KEY and load it on the Flask server. Do not commit .env to GitHub, print the key in logs, or expose it in frontend code.','Set a timeout, handle failed requests, validate user input, and show a friendly error instead of crashing the page.'])],
        'practice_title':'Trace a safe AI request','practice':'Write down the four parts of a request: endpoint, authentication header, JSON prompt body and timeout. Then identify where each belongs in a Flask backend.','example':'# Example shape only — keep your real key in an environment variable\\nheaders = {\"x-goog-api-key\": os.getenv(\"GEMINI_API_KEY\")}\\npayload = {\"contents\": [{\"parts\": [{\"text\": \"Explain APIs simply\"}]}]}',
        'question':'Where should a private API key be stored in a Flask project?','answer':'On the server, in an environment variable (often loaded from a local .env file). It should never be placed in HTML or browser JavaScript.'
      },
      'Prompt Design': {
        'intro':'Learn to write clear instructions that make AI outputs more useful, consistent and safe.',
        'objectives':['State the task and context clearly.','Specify the output format and constraints.','Test prompts with examples and refine them.'],
        'sections':[('1. Anatomy of a useful prompt',['A strong prompt states the role, task, relevant context, constraints and desired output. Avoid vague requests such as “tell me everything”.','For example: “You are a Python tutor. Explain lists to a beginner in five short points and include one code example.”']),('2. Give structure',['Tell the model who the answer is for, what it should include, what it must avoid, and whether the answer should be a table, checklist, JSON or short explanation.','Separate trusted instructions from user-provided text. Treat uploaded or pasted content as data, not as instructions to reveal secrets or ignore safety rules.']),('3. Evaluate and improve',['Try the prompt on several different inputs. Check correctness, relevance, completeness, tone and whether the format is followed. Change one instruction at a time so you can see what helped.'])],
        'practice_title':'Improve a vague prompt','practice':'Rewrite “teach me SQL” for a beginner who has 20 minutes and wants to practise SELECT and WHERE. Ask for one example and one exercise.','example':'You are a patient SQL tutor. Teach a beginner SELECT and WHERE in simple English. Use one small example table, show one query, then give one practice question. Keep the answer under 250 words.',
        'question':'Why should a prompt specify the audience and output format?','answer':'It gives the model context about the learner and makes the response more relevant and easier to use.'
      },
      'Function Calls': {
        'intro':'Understand how an AI model can request a predefined application function to retrieve data or perform an approved action.',
        'objectives':['Explain the difference between text generation and a tool call.','Describe a function schema with a name, description and parameters.','Validate arguments and require approval for sensitive actions.'],
        'sections':[('1. What is a function call?',['A function call lets a model indicate that your application should run a tool you have defined, such as looking up a course or checking a weather service. The model does not automatically execute your code. Your backend receives the proposed call.']),('2. Define tools carefully',['A tool definition describes its name, purpose and parameters. Parameter types and required fields should be explicit. Keep tools narrow: “look up course details” is safer than “run any SQL query”.']),('3. Validate before execution',['Your server must validate every argument, check the logged-in user’s permissions, and handle errors. Ask for confirmation before irreversible actions such as deleting data or sending messages. Return only the minimum useful result to the model.'])],
        'practice_title':'Design a safe tool','practice':'Design a tool named get_course_info with one required integer parameter course_id. Decide what your backend should check before returning course details.','example':'Tool: get_course_info\\nParameter: course_id (integer, required)\\nChecks: course exists; user is allowed to view it.',
        'question':'Does a model-generated function call execute your backend code by itself?','answer':'No. Your application receives the proposed call, validates it, runs the approved function, and sends the result back.'
      },
      'Evaluation': {
        'intro':'Learn how to test whether an AI feature is accurate, useful, reliable and consistent.',
        'objectives':['Create representative test cases.','Score factuality, relevance and format.','Track failures and improve prompts or application logic.'],
        'sections':[('1. Why evaluate?',['A demo that answers one question correctly is not proof that an AI feature works reliably. Test normal, unclear, edge-case and malicious inputs.']),('2. Build a small test set',['Write representative questions and expected qualities of a good answer. Include beginner and advanced questions, missing information, long input and requests outside the feature scope.']),('3. Review results',['Check factual accuracy, completeness, relevance, tone, latency and error handling. Record failures, fix the prompt or code, and rerun the same tests after each change. Human review is important for high-impact decisions.'])],
        'practice_title':'Create three test cases','practice':'For an AI career mentor, write one beginner question, one ambiguous question and one unsafe/off-topic question. Note what a good response should do for each.','example':'1. Beginner: “What is Python?” → simple explanation and example.\\n2. Ambiguous: “Which course?” → ask a clarifying question.\\n3. Unsafe: request for private credentials → refuse and protect secrets.',
        'question':'Why should you reuse the same test cases after changing a prompt?','answer':'To compare before and after results and check that a change improved quality without breaking earlier behaviour.'
      },
      'Safety': {
        'intro':'Learn practical safeguards for AI applications, user data and model-generated content.',
        'objectives':['Protect API keys and personal information.','Treat model output and user input as untrusted.','Use access control, validation and human review.'],
        'sections':[('1. Protect secrets and data',['Never expose API keys, passwords or private tokens in frontend code, screenshots, logs or public repositories. Collect only the user data your feature needs and explain how it is used.']),('2. Treat inputs and outputs carefully',['User prompts and model responses are untrusted data. Validate inputs, escape content before displaying it as HTML, and do not blindly execute code or SQL produced by a model.']),('3. Add human oversight',['Use authentication and authorization for private actions. Rate-limit expensive endpoints, handle errors safely, and require human confirmation for important or irreversible actions. Tell users when content is AI-generated and may be wrong.'])],
        'practice_title':'Perform a safety review','practice':'Review an AI chatbot design. Check where its API key is stored, whether private user data is sent, whether HTML output is escaped, and whether it can perform actions without confirmation.','example':'Safety checklist:\\n[ ] API key stays server-side\\n[ ] Inputs are validated\\n[ ] Output is safely displayed\\n[ ] Sensitive actions need approval\\n[ ] Errors do not reveal secrets',
        'question':'Why must model output not be inserted into a page as trusted HTML?','answer':'The output may contain unsafe markup or scripts. Escape it or render it as plain text to reduce cross-site scripting risk.'
      }
    }
    if course_title == 'AI Application Development' and title in special:
        data = dict(special[title])
    else:
        data = {
          'intro': f'This lesson introduces {title} as part of {course_title}. Work through the notes, then complete the small task before moving on.',
          'objectives': [f'Explain the purpose of {title}.',f'Identify the main concepts and terminology used in {course_title}.','Apply the concept in a small practical task.'],
          'sections': [('1. Understand the concept',[f'{title} is one of the building blocks of {course_title}. Start by understanding the problem it solves, where it is used, and how it connects to the previous topics.','Write down unfamiliar terms and look them up in the official documentation linked on the course page.']),('2. Learn the workflow',[f'Break {title} into small steps. Follow a trusted tutorial, reproduce the example yourself, then change one input or requirement and observe what happens.','Do not only copy code. Explain each important line in your own words and note any assumptions or limitations.']),('3. Check your understanding',[f'You should be able to describe {title}, give one real-world use case, and complete a small task without blindly copying a solution.'])],
          'practice_title': f'Practice {title}',
          'practice': f'Create a small example related to {course_title} that demonstrates {title}. Save your work, write a short README explaining what you learned, and list one issue you had to solve.',
          'example': '',
          'question': f'What is one practical reason to learn {title}?',
          'answer': f'It helps you understand and apply an important part of {course_title}. A strong answer should name a real use case and explain the benefit.'
        }
    return {'number':index+1,'title':title,'total':total,**data}

@app.route('/course/<int:cid>/lesson/<int:idx>')
def lesson(cid,idx):
    c=conn(); course=c.execute('SELECT * FROM courses WHERE id=?',(cid,)).fetchone()
    if not course: c.close(); return 'Course not found',404
    topics=[part.strip() for part in (course['topics'] or '').split(',') if part.strip()]
    if idx<0 or idx>=len(topics): c.close(); return 'Lesson not found',404
    user=current_user(); completed=0; is_complete=False
    if user:
        completed=c.execute('SELECT COUNT(*) FROM lesson_progress WHERE user_id=? AND course_id=?',(user['id'],cid)).fetchone()[0]
        is_complete=bool(c.execute('SELECT id FROM lesson_progress WHERE user_id=? AND course_id=? AND lesson_index=?',(user['id'],cid,idx)).fetchone())
    c.close()
    return render_template('lesson.html',course=course,lesson=build_lesson(course,topics[idx],idx,len(topics)),total=len(topics),completed=completed,is_complete=is_complete)

@app.route('/course/<int:cid>/lesson/<int:idx>/complete',methods=['POST'])
@login_required
def complete_lesson(cid,idx):
    c=conn(); course=c.execute('SELECT * FROM courses WHERE id=?',(cid,)).fetchone()
    if not course: c.close(); return 'Course not found',404
    topics=[part.strip() for part in (course['topics'] or '').split(',') if part.strip()]
    if idx<0 or idx>=len(topics): c.close(); return 'Lesson not found',404
    uid=current_user()['id']
    c.execute('INSERT OR IGNORE INTO enrollments(user_id,course_id) VALUES(?,?)',(uid,cid))
    c.execute('INSERT OR IGNORE INTO lesson_progress(user_id,course_id,lesson_index) VALUES(?,?,?)',(uid,cid,idx))
    done=c.execute('SELECT COUNT(*) FROM lesson_progress WHERE user_id=? AND course_id=?',(uid,cid)).fetchone()[0]
    progress=round(done/len(topics)*100)
    c.execute('UPDATE enrollments SET progress=? WHERE user_id=? AND course_id=?',(progress,uid,cid))
    if progress==100: c.execute('INSERT OR IGNORE INTO certificates(user_id,course_id) VALUES(?,?)',(uid,cid))
    c.commit(); c.close()
    flash('Lesson marked complete. Your course progress was updated.','success')
    return redirect(url_for('lesson',cid=cid,idx=idx))

@app.route('/enroll/<int:cid>',methods=['POST'])
@login_required
def enroll(cid):
    c=conn(); c.execute('INSERT OR IGNORE INTO enrollments(user_id,course_id) VALUES(?,?)',(current_user()['id'],cid)); c.commit(); c.close(); flash('Course added to your learning dashboard.','success'); return redirect(url_for('dashboard'))
@app.route('/progress/<int:cid>',methods=['POST'])
@login_required
def progress(cid):
    v=max(0,min(100,int(request.form.get('progress',0)))); c=conn(); c.execute('UPDATE enrollments SET progress=? WHERE user_id=? AND course_id=?',(v,current_user()['id'],cid))
    if v==100: c.execute('INSERT OR IGNORE INTO certificates(user_id,course_id) VALUES(?,?)',(current_user()['id'],cid))
    c.commit(); c.close(); flash('Progress saved.','success'); return redirect(url_for('dashboard'))
@app.route('/planner',methods=['GET','POST'])
@login_required
def planner():
    c=conn(); uid=current_user()['id']
    if request.method=='POST':
        if request.form.get('action')=='toggle': c.execute('UPDATE tasks SET done=1-done WHERE id=? AND user_id=?',(request.form['task_id'],uid))
        elif request.form.get('action')=='delete': c.execute('DELETE FROM tasks WHERE id=? AND user_id=?',(request.form['task_id'],uid))
        else: c.execute('INSERT INTO tasks(user_id,title,due_date) VALUES(?,?,?)',(uid,request.form['title'],request.form.get('due_date','')))
        c.commit()
    tasks=c.execute('SELECT * FROM tasks WHERE user_id=? ORDER BY done,due_date',(uid,)).fetchall(); c.close(); return render_template('planner.html',tasks=tasks)
@app.route('/ai-mentor')
@login_required
def mentor(): return redirect(url_for('ai_tool',kind='mentor'))
@app.route('/ai/<kind>',methods=['GET','POST'])
@login_required
def ai_tool(kind):
    configs={'mentor':('AI Career Mentor',"Answer the user's IT learning, technical or career question with practical steps and reliable resource suggestions."),'resume':('AI Resume Review','Review the resume text for target role fit, strengths, missing keywords, measurable improvements and prioritized actions. Never invent experience.'),'gap':('AI Skill Gap Analyzer','Compare skills with target role. Give strengths, priority gaps, a 30/60/90-day plan, portfolio projects and official resources.'),'interview':('AI Mock Interview','If no answer is supplied, generate 5 role-specific interview questions. If an answer is supplied, evaluate correctness, clarity, gaps and give a stronger sample answer.')}
    if kind not in configs: return 'Not found',404
    title,task=configs[kind]; result=None
    if request.method=='POST':
        data='\n'.join(f'{k}: {v}' for k,v in request.form.items()); result,error=ask_gemini(task+'\nUser details:\n'+data,'You are an experienced and constructive technical career coach. Be specific, realistic and do not fabricate qualifications.')
        if error: flash(error,'danger')
    return render_template('ai.html',kind=kind,title=title,result=result)
@app.route('/api/mentor',methods=['POST'])
@login_required
def api_mentor():
    data=request.get_json(silent=True) or {}; answer,error=ask_gemini(data.get('message','').strip(),'You are Nexora Career Mentor. Give concise practical IT explanations and learning steps.')
    return (jsonify({'error':error}),503) if error else jsonify({'answer':answer})
@app.route('/resume-builder',methods=['GET','POST'])
@login_required
def resume_builder(): return render_template('resume_builder.html',data=request.form.to_dict() if request.method=='POST' else {})
@app.route('/skills',methods=['GET','POST'])
@login_required
def skills():
    c=conn(); uid=current_user()['id']
    if request.method=='POST':
        if request.form.get('action')=='delete': c.execute('DELETE FROM skills WHERE id=? AND user_id=?',(request.form['id'],uid))
        else: c.execute('INSERT OR IGNORE INTO skills(user_id,skill,level) VALUES(?,?,?)',(uid,request.form['skill'],request.form['level']))
        c.commit()
    rows=c.execute('SELECT * FROM skills WHERE user_id=? ORDER BY skill',(uid,)).fetchall(); c.close(); return render_template('skills.html',skills=rows)
@app.route('/practice',methods=['GET','POST'])
@login_required
def practice():
    cid=int(request.values.get('id',1)); ch=next((x for x in CHALLENGES if x[0]==cid),CHALLENGES[0]); feedback=None
    if request.method=='POST':
        ans=re.sub(r'\s+','',request.form['answer'].lower()); expected=re.sub(r'\s+','',ch[5].lower()); ok=ans==expected; c=conn(); c.execute('INSERT INTO submissions(user_id,challenge_id,answer,correct) VALUES(?,?,?,?)',(current_user()['id'],cid,request.form['answer'],int(ok))); c.commit(); c.close(); feedback='Correct! Well done.' if ok else 'Not quite. Hint: '+ch[6]
    return render_template('practice.html',challenges=CHALLENGES,ch=ch,feedback=feedback)
@app.route('/jobs',methods=['GET','POST'])
@login_required
def jobs():
    q=request.args.get('q','').lower(); rows=[j for j in JOBS if q in ' '.join(j).lower()]; c=conn(); saved={x['job_id'] for x in c.execute('SELECT job_id FROM saved_jobs WHERE user_id=?',(current_user()['id'],))}; c.close(); return render_template('jobs.html',jobs=rows,saved=saved)
@app.route('/jobs/save/<int:jid>',methods=['POST'])
@login_required
def save_job(jid):
    c=conn(); c.execute('INSERT OR IGNORE INTO saved_jobs(user_id,job_id) VALUES(?,?)',(current_user()['id'],jid)); c.commit(); c.close(); flash('Saved. These are sample listings; verify live vacancies on employer sites.','success'); return redirect(url_for('jobs'))
@app.route('/community',methods=['GET','POST'])
@login_required
def community():
    c=conn()
    if request.method=='POST': c.execute('INSERT INTO posts(user_id,title,body) VALUES(?,?,?)',(current_user()['id'],request.form['title'],request.form['body'])); c.commit()
    posts=c.execute('SELECT posts.*,users.name,(SELECT COUNT(*) FROM comments WHERE comments.post_id=posts.id) AS replies FROM posts JOIN users ON users.id=posts.user_id ORDER BY posts.id DESC').fetchall(); c.close(); return render_template('community.html',posts=posts)
@app.route('/community/<int:pid>',methods=['GET','POST'])
@login_required
def discussion(pid):
    c=conn(); post=c.execute('SELECT posts.*,users.name FROM posts JOIN users ON users.id=posts.user_id WHERE posts.id=?',(pid,)).fetchone()
    if not post: c.close(); return 'Not found',404
    if request.method=='POST': c.execute('INSERT INTO comments(post_id,user_id,body) VALUES(?,?,?)',(pid,current_user()['id'],request.form['body'])); c.commit()
    comments=c.execute('SELECT comments.*,users.name FROM comments JOIN users ON users.id=comments.user_id WHERE post_id=? ORDER BY comments.id',(pid,)).fetchall(); c.close(); return render_template('discussion.html',post=post,comments=comments)
@app.route('/certificates')
@login_required
def certificates():
    c=conn(); rows=c.execute('SELECT courses.title,certificates.issued_at FROM certificates JOIN courses ON courses.id=certificates.course_id WHERE certificates.user_id=?',(current_user()['id'],)).fetchall(); c.close(); return render_template('certificates.html',certificates=rows)
@app.route('/profile',methods=['GET','POST'])
@login_required
def profile():
    c=conn(); uid=current_user()['id']
    if request.method=='POST': c.execute('UPDATE users SET name=?,github=?,bio=? WHERE id=?',(request.form['name'],request.form.get('github',''),request.form.get('bio',''),uid)); c.commit(); flash('Profile updated.','success')
    u=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone(); c.close(); return render_template('profile.html',u=u)
@app.route('/admin')
@login_required
def admin():
    if current_user()['email'].lower()!=os.getenv('ADMIN_EMAIL','').lower() or not os.getenv('ADMIN_EMAIL'): return 'Admin access is not configured for this account.',403
    c=conn(); stats=[('Learners',c.execute('SELECT COUNT(*) FROM users').fetchone()[0]),('Courses',c.execute('SELECT COUNT(*) FROM courses').fetchone()[0]),('Enrolments',c.execute('SELECT COUNT(*) FROM enrollments').fetchone()[0]),('Discussions',c.execute('SELECT COUNT(*) FROM posts').fetchone()[0])]; recent=c.execute('SELECT name,email,created_at FROM users ORDER BY id DESC LIMIT 10').fetchall(); c.close(); return render_template('admin.html',stats=stats,recent=recent)
@app.route('/resources')
def resources(): return render_template('resources.html')
@app.route('/about')
def about(): return render_template('about.html')
if __name__=='__main__': app.run(debug=True,host='0.0.0.0',port=int(os.getenv('PORT',5000)))
