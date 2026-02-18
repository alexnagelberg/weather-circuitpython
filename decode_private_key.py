import rsa

try:
    with open("./privatekey.pem", "rb") as file:
        private_key = file.read()
except:
    print("No file named rsa_private.pem found in directory.")
pk = rsa.PrivateKey.load_pkcs1(private_key)

print("Copy and paste this into your settings.toml file:\n")
print(f'private_key="{str(pk)[10:]}"')
