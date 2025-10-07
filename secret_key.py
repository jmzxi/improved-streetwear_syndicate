#para lang to sa pag generate ng secret key. no other uses.

import secrets
print(secrets.token_hex(32))
