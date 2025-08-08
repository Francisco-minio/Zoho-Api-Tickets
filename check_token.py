from dotenv import load_dotenv
import os
import requests

# Cargar variables de entorno
load_dotenv()

def check_token():
    # Obtener credenciales
    client_id = os.getenv('ZOHO_CLIENT_ID')
    client_secret = os.getenv('ZOHO_CLIENT_SECRET')
    refresh_token = os.getenv('ZOHO_REFRESH_TOKEN')
    org_id = "676790701"

    print("\n📋 Verificando credenciales...")
    print(f"Client ID: {client_id}")
    print(f"Client Secret: {client_secret[:10]}...")
    print(f"Refresh Token: {refresh_token[:20]}...")
    print(f"Org ID: {org_id}")

    # Intentar obtener un nuevo access token
    token_url = "https://accounts.zoho.com/oauth/v2/token"
    token_data = {
        'refresh_token': refresh_token,
        'client_id': client_id,
        'client_secret': client_secret,
        'grant_type': 'refresh_token'
    }

    print("\n🔄 Obteniendo access token...")
    response = requests.post(token_url, data=token_data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")

    if response.status_code == 200:
        token_info = response.json()
        access_token = token_info.get('access_token')
        scopes = token_info.get('scope', '').split()
        
        print("\n✅ Token obtenido correctamente")
        print("\n📋 Permisos del token:")
        for scope in scopes:
            print(f"- {scope}")

        # Probar el token con una llamada simple
        print("\n🔍 Probando token con la API...")
        headers = {
            'Authorization': f'Zoho-oauthtoken {access_token}',
            'orgId': org_id,
            'Content-Type': 'application/json'
        }

        # Probar obteniendo departamentos
        dept_url = "https://desk.zoho.com/api/v1/departments"
        dept_response = requests.get(dept_url, headers=headers)
        print(f"\nPrueba de Departamentos:")
        print(f"Status Code: {dept_response.status_code}")
        print(f"Response: {dept_response.text}")

        if dept_response.status_code == 200:
            print("\n✅ Token funciona correctamente!")
            return True
        else:
            print("\n❌ Error al probar el token")
            return False
    else:
        print("\n❌ Error obteniendo token")
        return False

if __name__ == "__main__":
    check_token() 