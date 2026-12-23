"""mk.py FAMILY_EXPR NAME OUT : write the generator input of one spec."""
import sys,fam
s=[s for s in eval(sys.argv[1],vars(fam)) if s[0]==sys.argv[2]][0]
open(sys.argv[3],'w').write(f"{s[1]} {len(s[2])}\n"+"\n".join(f"{a} "+" ".join(map(str,p)) for a,p in s[2])+"\n")
