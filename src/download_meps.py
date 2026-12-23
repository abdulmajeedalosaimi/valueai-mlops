"""Download and verify the exact official releases used in feasibility.
Run from project root; data/raw remains private and untracked."""
import urllib.request, hashlib, pathlib, zipfile
sources = {
252: ('https://meps.ahrq.gov/mepsweb/data_files/pufs/h252/h252dta.zip','19eb8557487bb4e443c4139fe6f0384d4eb03ed5f39fedd9244723793ff9810c'),
257: ('https://meps.ahrq.gov/data_files/pufs/h257/h257dta.zip','9d6d4568b7e434a905a59c321fb8157ae11a2d856f2c7497febc3444624015e0')}
root=pathlib.Path('data/raw'); root.mkdir(parents=True,exist_ok=True)
for n,(url,sha) in sources.items():
 p=root/f'h{n}dta.zip'
 urllib.request.urlretrieve(url,p)
 actual=hashlib.sha256(p.read_bytes()).hexdigest()
 if actual!=sha: raise RuntimeError(f'HC-{n}: release differs from archived checksum: {actual}; review before analysis')
 with zipfile.ZipFile(p) as z:
  expected=f'h{n}.dta'
  with z.open(expected) as f: (root/expected).write_bytes(f.read())
 print(f'HC-{n}: verified')
