import csv
import io
import statistics
import time
import streamlit as st
from sha256 import sha256
from avalanche import avalanche, batch
from collision import collision_test
from password import password_record, verify_password

st.set_page_config(page_title='HASH LAB | Team 7', page_icon='🔐', layout='wide')
st.markdown('''<style>
.stApp {background: radial-gradient(ellipse at 85% 0%,#163c50 0%,#091724 36%,#080f1b 75%); color:#e8f3ff;}
.block-container {max-width:1050px; padding-top:2rem; padding-bottom:3rem;}
.hero {background:linear-gradient(125deg,#122b40,#0d1c2e);border:1px solid #2e8092;border-radius:22px;padding:24px 28px;margin-bottom:22px;box-shadow:0 12px 36px #0006,inset 0 1px 0 #6edee833;}
.hero h1 {font-size:clamp(2rem,6vw,3.8rem);line-height:1.1;margin:8px 0;color:#d5fbff;letter-spacing:-1px;}
.kicker {color:#65e4e9;font-size:.8rem;letter-spacing:3px;font-weight:700;}
.hero p {color:#a9c5da;margin:8px 0 0;}
[data-testid="stMetric"] {background:linear-gradient(140deg,#172f45,#0d2032);border:1px solid #2d5168;border-radius:14px;padding:14px;box-shadow:0 5px 15px #0004;}
[data-testid="stMetricValue"] {color:#66e9db;}
.stButton button,.stDownloadButton button {border-radius:10px;border:1px solid #438c9c;}
.stButton button[kind="primary"] {background:#187b85;color:white;}
[data-testid="stCodeBlock"] {border:1px solid #28465c;border-radius:12px;}
</style><div class="hero"><div class="kicker">TEAM 07 &nbsp; / &nbsp; CYBERSECURITY PROJECT</div><h1>HASH LAB</h1><p>Cryptographic Hash Function Analyzer · Python security experiments</p></div>''', unsafe_allow_html=True)
if 'metrics' not in st.session_state: st.session_state.metrics=[]
if 'record' not in st.session_state: st.session_state.record=None

def log(module, **metrics):
    st.session_state.metrics.extend((module,k,str(v)) for k,v in metrics.items())

page=st.selectbox('Choose a module', ['Dashboard','01 · SHA-256 Generator','02 · Avalanche Effect','03 · Collision Resistance','04 · Password Hashing','About project'])
if page=='Dashboard':
    st.header('Explore cryptographic hashing')
    st.write('Four interactive experiments. Choose a module above to start.')
    for col, (title,desc) in zip(st.columns(2), [('01 / SHA-256','Generate a fixed-length digest from any text.'),('02 / Avalanche','Flip one input bit and measure the output changes.')]):
        with col:
            with st.container(border=True): st.subheader(title); st.write(desc)
    for col, (title,desc) in zip(st.columns(2), [('03 / Collision','Compare full and shortened SHA-256 digests.'),('04 / Passwords','Explore salted password verification with PBKDF2.')]):
        with col:
            with st.container(border=True): st.subheader(title); st.write(desc)
    st.info('Educational tool: use fictional inputs only. Hashing is not encryption.')
elif page.startswith('01'):
    st.header('SHA-256 Generator')
    text=st.text_area('Input text',value='hello',max_chars=4096)
    if st.button('Generate hash',type='primary'):
        data=text.encode('utf-8'); start=time.perf_counter(); digest=sha256(data); ms=(time.perf_counter()-start)*1000
        st.code(digest,language=None)
        a,b,c=st.columns(3); a.metric('Input bytes',len(data)); b.metric('Output bits',256); c.metric('Time (ms)',f'{ms:.4f}')
        st.caption('64 hexadecimal characters. Same input produces the same digest.')
        log('SHA-256',input_bytes=len(data),output_bits=256,time_ms=f'{ms:.4f}')
elif page.startswith('02'):
    st.header('Avalanche Effect')
    text=st.text_input('Original text',value='hello',max_chars=4096)
    data=text.encode('utf-8')
    idx=st.number_input('Bit index (0 = least significant bit of first byte)',min_value=0,max_value=max(0,len(data)*8-1),value=0,step=1)
    if st.button('Flip one bit',type='primary',disabled=not data):
        a,b,count,pct,changed=avalanche(data,int(idx))
        st.metric('Changed output bits',f'{count}/256',f'{pct:.2f}% of digest',delta_color='off'); st.progress(pct/100)
        st.write('Modified input:',changed.decode('utf-8',errors='replace')); st.caption('Modified bytes (hex): '+changed.hex())
        st.write('Original digest'); st.code(a,language=None); st.write('Modified digest'); st.code(b,language=None)
        log('Avalanche',changed_bits=count,percentage=f'{pct:.2f}')
    if st.button('Run 100 trials'):
        counts=batch(); mean=statistics.mean(counts)
        st.metric('Average change',f'{mean/256*100:.2f}%'); st.caption(f'100 generated messages | Range: {min(counts)}–{max(counts)} bits')
        st.bar_chart({'Changed bits':counts},y_label='Bits changed',x_label='Trial')
        log('Avalanche batch',trials=len(counts),mean_changed_bits=mean,mean_percent=f'{mean/256*100:.2f}')
elif page.startswith('03'):
    st.header('Collision Resistance')
    n=st.number_input('Number of distinct messages',min_value=1,max_value=100000,value=10000,step=100)
    a,b=st.columns(2); full=a.button('Test full SHA-256',type='primary'); short=b.button('Test 16-bit prefix')
    if full or short:
        bits=256 if full else 16
        total,unique,repeats,first,elapsed=collision_test(int(n),bits)
        a,b,c=st.columns(3); a.metric('Messages',total); b.metric('Unique digests',unique); c.metric('Repeated digests',repeats)
        st.caption(f'{bits}-bit output | {elapsed*1000:.2f} ms')
        if first: st.code(f'{first[0]} and {first[1]}\nMatching prefix: {first[2]}',language=None)
        st.info('A shortened prefix collision is not a full SHA-256 collision. No observed collision does not prove impossibility.')
        log('Collision',bits=bits,messages=total,unique=unique,repeats=repeats,time_ms=f'{elapsed*1000:.2f}')
elif page.startswith('04'):
    st.header('Password Hashing')
    st.warning('Use fictional demo passwords only. This is an educational web app, not a real login service.')
    st.caption('PBKDF2-HMAC-SHA256 · 16-byte random salt · 600,000 iterations')
    def register():
        value=st.session_state.get('register_input','')
        if not value: st.session_state.password_message=('error','Enter a fictional password first.'); return
        st.session_state.record=password_record(value)
        st.session_state.register_input=''
        st.session_state.password_message=('success','Demo password registered. Enter it again to verify.')
        log('Password',registered=True)
    def verify():
        if st.session_state.record is None: st.session_state.password_message=('error','Register a demo password first.'); return
        valid=verify_password(st.session_state.get('verify_input',''),st.session_state.record)
        st.session_state.verify_input=''
        st.session_state.password_message=('success' if valid else 'error','Access Granted' if valid else 'Access Denied')
        log('Password',verified=valid)
    def reset():
        st.session_state.record=None; st.session_state.register_input=''; st.session_state.verify_input=''; st.session_state.password_message=('info','Demo record cleared.')
    st.text_input('Register demo password',type='password',key='register_input',max_chars=128)
    st.button('Register demo',on_click=register,type='primary')
    if st.session_state.record:
        salt,digest,rounds=st.session_state.record
        st.caption('Demo record in this browser session (salt and derived value only):')
        st.code(f'Salt: {salt.hex()}\nDerived value: {digest.hex()}\nIterations: {rounds}',language=None)
    st.text_input('Verify demo password',type='password',key='verify_input',max_chars=128)
    st.button('Verify password',on_click=verify)
    if 'password_message' in st.session_state:
        kind,msg=st.session_state.password_message; getattr(st,kind)(msg)
    st.button('Clear demo record',on_click=reset)
else:
    st.header('About HASH LAB')
    st.write('Team 7 · Cryptographic Hash Function Analyzer')
    st.write('A Python-based academic tool for exploring SHA-256, avalanche behavior, collision resistance, and password hashing.')
    st.write('This web edition reuses the four modules from the desktop version. SHA-256 is provided by Python hashlib.')
    st.write('References: [NIST FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final) · [Python hashlib](https://docs.python.org/3/library/hashlib.html) · [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)')

st.divider()
if st.session_state.metrics:
    out=io.StringIO(); writer=csv.writer(out); writer.writerow(['Module','Metric','Value']); writer.writerows(st.session_state.metrics)
    st.download_button('Export experiment results (CSV)',data=out.getvalue(),file_name='hash_lab_results.csv',mime='text/csv')
st.caption('HASH LAB / TEAM 7 · Experiments only · No account required for public deployment')
