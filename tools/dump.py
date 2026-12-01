import sys
s=open('orig/js/freelance.js',encoding='utf-8',errors='replace').read()
a=int(sys.argv[1]); b=int(sys.argv[2])
print(s[a:b])
