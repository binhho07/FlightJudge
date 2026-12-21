"""Local runner for trusted personal code only."""
from pathlib import Path
import os,sys,json,subprocess,tempfile,shutil,re
root=Path(__file__).resolve().parent
dirs=sorted((root/'problems').iterdir())
def compiler():
    if os.getenv('CXX'):return os.getenv('CXX')
    for v in range(20,10,-1):
        if shutil.which('g++-'+str(v)):return 'g++-'+str(v)
    return 'g++'
def judge(d,source):
    meta=json.loads((d/'meta.json').read_text())
    with tempfile.TemporaryDirectory() as temp:
        exe=Path(temp)/'solution'
        if subprocess.run([compiler(),'-O2','-std=gnu++17','-DONLINE_JUDGE',str(source.resolve()),'-o',str(exe)]).returncode:
            print('CE');return False
        tests=sorted((d/'tests').glob('*.in'))
        assert tests
        for inp in tests:
            ans=inp.with_suffix('.ans')
            output=Path(temp)/'out'
            with inp.open('rb') as fin,output.open('wb') as fout:
                try:
                    proc=subprocess.run([str(exe)],cwd=temp,stdin=fin,stdout=fout,timeout=meta['time_ms']/1000)
                except subprocess.TimeoutExpired:
                    print('TLE',inp);return False
            if proc.returncode:
                print('RE',inp,proc.returncode);return False
            if meta['checker']=='tokens':
                ok=ans.read_bytes().split()==output.read_bytes().split()
            else:
                ok=subprocess.run([sys.executable,str(d/'checker.py'),str(inp),str(output)]).returncode==0
            if not ok:
                print('WA',inp)
                if '--reveal' in sys.argv:
                    for name,f in [('Input',inp),('Reference',ans),('Yours',output)]:
                        with f.open('rb') as stream:print(name,stream.read(1200).decode(errors='replace'),sep='\n')
                return False
        print('AC',d.name,len(tests),'files');return True
if __name__=='__main__':
    if len(sys.argv)==1:
        for d in dirs:print(d.name,json.loads((d/'meta.json').read_text())['title'])
    elif sys.argv[1]=='--self-test':
        sys.exit(int(not all(judge(d,d/'solutions/reference.cpp') for d in dirs)))
    else:
        assert 1<=int(sys.argv[1])<=len(dirs)
        sys.exit(int(not judge(dirs[int(sys.argv[1])-1],Path(sys.argv[2]))))
