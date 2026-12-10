import os
import sys
import subprocess

roots = [d for d in os.listdir('contrib') if os.path.isdir(os.path.join('contrib', d))]
pp = os.pathsep.join([os.path.join('contrib', r) for r in roots] + [os.environ.get('PYTHONPATH', '')])
os.environ['PYTHONPATH'] = pp
sys.exit(subprocess.call([sys.executable, '-m', 'pytest'] + sys.argv[1:]))
