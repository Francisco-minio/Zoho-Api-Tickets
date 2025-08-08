from flask import Flask, render_template, request, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email
from dotenv import load_dotenv
import os
import requests
import time

# Cargar variables de entorno
load_dotenv()

# Configuración de Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')

# Variables de entorno de Zoho
ZOHO_CLIENT_ID = os.getenv('ZOHO_CLIENT_ID')
ZOHO_CLIENT_SECRET = os.getenv('ZOHO_CLIENT_SECRET')
ZOHO_REFRESH_TOKEN = os.getenv('ZOHO_REFRESH_TOKEN')
ZOHO_ORG_ID = os.getenv('ZOHO_ORG_ID')

class TicketForm(FlaskForm):
    subject = StringField('Asunto', validators=[DataRequired()])
    description = TextAreaField('Descripción', validators=[DataRequired()])
    email = StringField('Email de contacto', validators=[DataRequired(), Email()])
    priority = SelectField('Prioridad', choices=[
        ('Low', 'Baja'),
        ('Medium', 'Media'),
        ('High', 'Alta'),
        ('Urgent', 'Urgente')
    ], validators=[DataRequired()])
    department = SelectField('Departamento', choices=[('', '-- Seleccionar departamento (opcional) --')])
    submit = SubmitField('Crear Ticket')

class ZohoDeskAPI:
    def __init__(self, client_id, client_secret, refresh_token, org_id):
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self.org_id = org_id
        self.base_url = "https://desk.zoho.com/api/v1"
        self.access_token = None

    def get_access_token(self, force_refresh=False):
        """Obtiene un access token válido"""
        if force_refresh:
            self.access_token = None
            
        if not self.access_token:
            token_url = "https://accounts.zoho.com/oauth/v2/token"
            data = {
                'refresh_token': self.refresh_token,
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'grant_type': 'refresh_token'
            }
            try:
                print(f"\n🔄 Obteniendo token de acceso...")
                
                response = requests.post(token_url, data=data)
                
                if response.status_code == 200:
                    token_data = response.json()
                    self.access_token = token_data.get('access_token')
                    print(f"✅ Token obtenido: {self.access_token[:20]}...")
                    
                    # Verificar permisos
                    scopes = token_data.get('scope', '').split()
                    print("\n📋 Permisos del token:")
                    for scope in scopes:
                        print(f"   - {scope}")
                elif response.status_code == 400 and "too many requests" in response.text.lower():
                    print(f"⚠️ Rate limit alcanzado. Esperando 30 segundos...")
                    time.sleep(30)  # Esperar 30 segundos
                    print(f"🔄 Reintentando después del rate limit...")
                    response = requests.post(token_url, data=data)
                    
                    if response.status_code == 200:
                        token_data = response.json()
                        self.access_token = token_data.get('access_token')
                        print(f"✅ Token obtenido después del retry: {self.access_token[:20]}...")
                        
                        # Verificar permisos
                        scopes = token_data.get('scope', '').split()
                        print("\n📋 Permisos del token:")
                        for scope in scopes:
                            print(f"   - {scope}")
                    else:
                        raise Exception(f"Error después del retry: {response.text}")
                else:
                    raise Exception(f"Error obteniendo token: {response.text}")
                    
            except Exception as e:
                print(f"❌ Error en get_access_token: {str(e)}")
                raise
        return self.access_token

    def make_request(self, method, endpoint, params=None, json=None, retry_count=0):
        """Método centralizado para hacer peticiones con reintentos"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = {
            'Authorization': f'Zoho-oauthtoken {self.get_access_token()}',
            'orgId': self.org_id,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        try:
            print(f"\n📡 {method.upper()}: {url}")
            if params:
                print(f"Params: {params}")
            if json:
                print(f"Data: {json}")
                
            response = requests.request(method, url, headers=headers, params=params, json=json)
            print(f"Status Code: {response.status_code}")
            
            # Si el token expiró, obtener uno nuevo y reintentar
            if response.status_code == 401 and retry_count < 2:
                print("⚠️ Token expirado, reintentando...")
                self.get_access_token(force_refresh=True)
                return self.make_request(method, endpoint, params, json, retry_count + 1)
            
            # Verificar errores en la respuesta
            if response.status_code >= 400:
                try:
                    response_data = response.json()
                    error_msg = response_data.get('message', 'Error desconocido')
                    raise Exception(f"Error del servidor ({response.status_code}): {error_msg}")
                except ValueError:
                    raise Exception(f"Error del servidor ({response.status_code}): {response.text}")
            
            return response
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error de red: {str(e)}")
            if retry_count < 2:
                print("⏳ Reintentando en 5 segundos...")
                time.sleep(5)
                return self.make_request(method, endpoint, params, json, retry_count + 1)
            raise Exception(f"Error de conexión después de {retry_count} intentos: {str(e)}")

    def get_departments(self):
        try:
            response = self.make_request('GET', 'departments')
            
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            else:
                raise Exception(f"Error obteniendo departamentos: {response.text}")
                
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            raise

    def get_or_create_contact(self, email):
        try:
            # Primero buscar el contacto
            search_response = self.make_request('GET', 'contacts/search', params={'email': email})
            
            if search_response.status_code == 200:
                data = search_response.json()
                contacts = data.get('data', [])
                if contacts:
                    contact_id = contacts[0]['id']
                    print(f"✅ Contacto encontrado: {contact_id}")
                    return contact_id
            
            # Si no existe, crear nuevo contacto
            contact_data = {
                'lastName': email.split('@')[0],
                'firstName': 'Cliente',
                'email': email,
                'type': 'customer'
            }
            
            create_response = self.make_request('POST', 'contacts', json=contact_data)
            
            if create_response.status_code in [200, 201]:
                data = create_response.json()
                contact_id = data.get('id')
                print(f"✅ Nuevo contacto creado: {contact_id}")
                return contact_id
            else:
                raise Exception(f"Error creando contacto: {create_response.text}")
                
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            raise

    def create_ticket(self, subject, description, contact_email, priority, department_id=None):
        try:
            # Primero obtenemos o creamos el contacto
            contact_id = self.get_or_create_contact(contact_email)
            
            # Si no se proporciona department_id, obtener el departamento por defecto
            if not department_id:
                departments = self.get_departments()
                if departments:
                    department_id = departments[0]['id']  # Usar el primer departamento disponible
                    print(f"🔧 Usando departamento por defecto: {departments[0]['name']} (ID: {department_id})")
            
            # Datos del ticket
            ticket_data = {
                "subject": subject,
                "description": description,
                "contactId": str(contact_id),
                "priority": priority,
                "channel": "Web",
                "status": "Open",
                "departmentId": str(department_id)
            }

            response = self.make_request('POST', 'tickets', json=ticket_data)
            
            if response.status_code not in [200, 201]:
                raise Exception(f"Error creando ticket: {response.text}")

            return response.json()

        except Exception as e:
            print(f"❌ Error inesperado: {str(e)}")
            raise

    def get_tickets(self, limit=100, status=None, email=None):
        """Obtiene la lista de tickets con filtros"""
        try:
            # Parámetros base
            params = {
                'limit': limit,
                'sortBy': 'createdTime',
                'include': 'contacts,departments'
            }

            # Agregar filtros válidos
            if status:
                params['status'] = status
            
            # Si hay email, primero buscar el contacto
            if email:
                contact_id = None
                contact_response = self.make_request('GET', 'contacts/search', params={'email': email})
                
                if contact_response.status_code == 200:
                    contacts = contact_response.json().get('data', [])
                    if contacts:
                        contact_id = contacts[0]['id']
                        params['contactId'] = contact_id
            
            response = self.make_request('GET', 'tickets', params=params)
            
            if response.status_code == 200:
                return response.json().get('data', [])
            else:
                raise Exception(f"Error obteniendo tickets: {response.text}")
                
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            raise

    def get_ticket_statuses(self):
        """Obtiene la lista de estados posibles"""
        return [
            "Open",
            "On Hold",
            "Escalated",
            "Closed",
            "Pending",
            "In Progress"
        ]

# Instancia global de la API
zoho_api = ZohoDeskAPI(ZOHO_CLIENT_ID, ZOHO_CLIENT_SECRET, ZOHO_REFRESH_TOKEN, ZOHO_ORG_ID)

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/create_ticket', methods=['GET', 'POST'])
def create_ticket():
    """Crear un nuevo ticket"""
    form = TicketForm()
    
    if request.method == 'GET':
        try:
            departments = zoho_api.get_departments()
            if departments:
                form.department.choices = [('', '-- Seleccionar departamento (opcional) --')] + [(str(d['id']), d['name']) for d in departments]
            else:
                form.department.choices = [('', '-- Departamentos no disponibles --')]
        except Exception as e:
            print(f"❌ Error cargando departamentos: {str(e)}")
            form.department.choices = [('', '-- Error cargando departamentos --')]
    
    if form.validate_on_submit():
        try:
            department_id = form.department.data if form.department.data else None
            
            print(f"\n📋 Datos del formulario:")
            print(f"Asunto: {form.subject.data}")
            print(f"Email: {form.email.data}")
            print(f"Prioridad: {form.priority.data}")
            print(f"Departamento: {department_id}")
            
            ticket_data = zoho_api.create_ticket(
                subject=form.subject.data,
                description=form.description.data,
                contact_email=form.email.data,
                priority=form.priority.data,
                department_id=department_id
            )
            
            flash(f'¡Ticket creado exitosamente! ID: {ticket_data.get("id")}', 'success')
            return redirect(url_for('index'))
            
        except Exception as e:
            print(f"❌ Error en create_ticket route: {str(e)}")
            flash(f'Error creando ticket: {str(e)}', 'error')
    
    return render_template('create_ticket.html', form=form)

@app.route('/tickets')
def list_tickets():
    try:
        # Obtener parámetros de filtro
        status = request.args.get('status')
        email = request.args.get('email')
        
        # Obtener tickets con filtros
        tickets = zoho_api.get_tickets(status=status, email=email)
        
        # Obtener lista de estados para el filtro
        statuses = zoho_api.get_ticket_statuses()
        
        return render_template(
            'tickets.html',
            tickets=tickets,
            statuses=statuses,
            current_status=status,
            current_email=email
        )
    except Exception as e:
        flash(f'Error obteniendo tickets: {str(e)}', 'error')
        return render_template('tickets.html', tickets=[], statuses=[], current_status=None, current_email=None)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001) 