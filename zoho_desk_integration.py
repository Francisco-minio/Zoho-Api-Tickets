"""
Módulo de integración para Zoho Desk Tickets (Versión Corregida)
Permite integrar el sistema de tickets en otros sistemas Flask existentes
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Email, Optional
from dotenv import load_dotenv
import os
import requests
import time
import json

# Cargar variables de entorno
load_dotenv()

class ZohoDeskAPI:
    """Clase para manejar la API de Zoho Desk"""
    
    def __init__(self, client_id=None, client_secret=None, refresh_token=None, org_id=None):
        # Usar parámetros o variables de entorno
        self.client_id = client_id or os.getenv('ZOHO_CLIENT_ID')
        self.client_secret = client_secret or os.getenv('ZOHO_CLIENT_SECRET')
        self.refresh_token = refresh_token or os.getenv('ZOHO_REFRESH_TOKEN')
        self.org_id = org_id or os.getenv('ZOHO_ORG_ID')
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
                response = requests.post(token_url, data=data)
                
                if response.status_code == 200:
                    token_data = response.json()
                    self.access_token = token_data.get('access_token')
                elif response.status_code == 400 and "too many requests" in response.text.lower():
                    time.sleep(30)
                    response = requests.post(token_url, data=data)
                    if response.status_code == 200:
                        token_data = response.json()
                        self.access_token = token_data.get('access_token')
                    else:
                        raise Exception(f"Error después del retry: {response.text}")
                else:
                    raise Exception(f"Error obteniendo token: {response.text}")
                    
            except Exception as e:
                raise
        return self.access_token

    def make_request(self, method, endpoint, params=None, json_data=None, retry_count=0):
        """Método centralizado para hacer peticiones con reintentos"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = {
            'Authorization': f'Zoho-oauthtoken {self.get_access_token()}',
            'orgId': self.org_id,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        try:
            response = requests.request(method, url, headers=headers, params=params, json=json_data)
            
            # Si el token expiró, obtener uno nuevo y reintentar
            if response.status_code == 401 and retry_count < 2:
                self.get_access_token(force_refresh=True)
                return self.make_request(method, endpoint, params, json_data, retry_count + 1)
            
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
            if retry_count < 2:
                time.sleep(5)
                return self.make_request(method, endpoint, params, json_data, retry_count + 1)
            raise Exception(f"Error de conexión después de {retry_count} intentos: {str(e)}")

    def get_departments(self):
        """Obtiene la lista de departamentos"""
        try:
            response = self.make_request('GET', 'departments')
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            else:
                raise Exception(f"Error obteniendo departamentos: {response.text}")
        except Exception as e:
            raise

    def get_or_create_contact(self, email, first_name=None, last_name=None):
        """Obtiene o crea un contacto"""
        try:
            # Primero buscar el contacto
            search_response = self.make_request('GET', 'contacts/search', params={'email': email})
            
            if search_response.status_code == 200:
                data = search_response.json()
                contacts = data.get('data', [])
                if contacts:
                    contact_id = contacts[0]['id']
                    return contact_id
            
            # Si no existe, crear nuevo contacto
            contact_data = {
                'lastName': last_name or email.split('@')[0],
                'firstName': first_name or 'Cliente',
                'email': email,
                'type': 'customer'
            }
            
            create_response = self.make_request('POST', 'contacts', json_data=contact_data)
            
            if create_response.status_code in [200, 201]:
                data = create_response.json()
                contact_id = data.get('id')
                return contact_id
            else:
                raise Exception(f"Error creando contacto: {create_response.text}")
                
        except Exception as e:
            raise

    def create_ticket(self, subject, description, contact_email, priority, department_id=None, 
                     custom_fields=None, external_id=None):
        """Crea un ticket con campos personalizados"""
        try:
            # Obtener o crear contacto
            contact_id = self.get_or_create_contact(contact_email)
            
            # Si no se proporciona department_id, obtener el departamento por defecto
            if not department_id:
                departments = self.get_departments()
                if departments:
                    department_id = departments[0]['id']
            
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
            
            # Agregar campos personalizados si se proporcionan
            if custom_fields:
                ticket_data.update(custom_fields)
            
            # Agregar ID externo si se proporciona
            if external_id:
                if "cf" not in ticket_data:
                    ticket_data["cf"] = {}
                ticket_data["cf"]["external_id"] = str(external_id)

            response = self.make_request('POST', 'tickets', json_data=ticket_data)
            
            if response.status_code not in [200, 201]:
                raise Exception(f"Error creando ticket: {response.text}")

            return response.json()

        except Exception as e:
            raise

    def get_tickets(self, limit=100, status=None, email=None, external_id=None):
        """Obtiene la lista de tickets con filtros"""
        try:
            params = {
                'limit': limit,
                'sortBy': 'createdTime',
                'include': 'contacts,departments'
            }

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
                tickets = response.json().get('data', [])
                
                # Filtrar por external_id si se proporciona
                if external_id:
                    tickets = [t for t in tickets if t.get('cf', {}).get('external_id') == str(external_id)]
                
                return tickets
            else:
                raise Exception(f"Error obteniendo tickets: {response.text}")
                
        except Exception as e:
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

class TicketForm(FlaskForm):
    """Formulario para crear tickets"""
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
    external_id = HiddenField('ID Externo')  # Campo para asociar con tu sistema
    submit = SubmitField('Crear Ticket')

def create_zoho_desk_blueprint(api_instance=None, template_folder='templates', 
                              url_prefix='/zoho-tickets', custom_fields=None):
    """
    Crea un Blueprint de Flask para integrar el sistema de tickets
    
    Args:
        api_instance: Instancia de ZohoDeskAPI (opcional)
        template_folder: Carpeta de plantillas
        url_prefix: Prefijo de URL para las rutas
        custom_fields: Diccionario de campos personalizados adicionales
    """
    
    zoho_bp = Blueprint('zoho_desk', __name__, 
                       template_folder=template_folder,
                       url_prefix=url_prefix)
    
    # Usar la instancia proporcionada o crear una nueva
    zoho_api = api_instance or ZohoDeskAPI()
    
    @zoho_bp.route('/')
    def index():
        """Página principal de tickets"""
        return render_template('zoho_tickets/index.html')
    
    @zoho_bp.route('/create', methods=['GET', 'POST'])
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
                form.department.choices = [('', '-- Error cargando departamentos --')]
        
        if form.validate_on_submit():
            try:
                department_id = form.department.data if form.department.data else None
                external_id = form.external_id.data
                
                # Preparar campos personalizados
                ticket_custom_fields = custom_fields or {}
                if external_id:
                    if "cf" not in ticket_custom_fields:
                        ticket_custom_fields["cf"] = {}
                    ticket_custom_fields["cf"]["external_id"] = external_id
                
                ticket_data = zoho_api.create_ticket(
                    subject=form.subject.data,
                    description=form.description.data,
                    contact_email=form.email.data,
                    priority=form.priority.data,
                    department_id=department_id,
                    custom_fields=ticket_custom_fields,
                    external_id=external_id
                )
                
                flash(f'¡Ticket creado exitosamente! ID: {ticket_data.get("id")}', 'success')
                return redirect(url_for('zoho_desk.index'))
                
            except Exception as e:
                flash(f'Error creando ticket: {str(e)}', 'error')
        
        return render_template('zoho_tickets/create_ticket.html', form=form)
    
    @zoho_bp.route('/list')
    def list_tickets():
        """Lista de tickets"""
        try:
            status = request.args.get('status')
            email = request.args.get('email')
            external_id = request.args.get('external_id')
            
            tickets = zoho_api.get_tickets(status=status, email=email, external_id=external_id)
            statuses = zoho_api.get_ticket_statuses()
            
            return render_template(
                'zoho_tickets/tickets.html',
                tickets=tickets,
                statuses=statuses,
                current_status=status,
                current_email=email,
                current_external_id=external_id
            )
        except Exception as e:
            flash(f'Error obteniendo tickets: {str(e)}', 'error')
            return render_template('zoho_tickets/tickets.html', tickets=[], statuses=[], 
                                 current_status=None, current_email=None, current_external_id=None)
    
    @zoho_bp.route('/api/create', methods=['POST'])
    def api_create_ticket():
        """API endpoint para crear tickets programáticamente"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({'error': 'No se proporcionaron datos'}), 400
            
            required_fields = ['subject', 'description', 'contact_email', 'priority']
            for field in required_fields:
                if field not in data:
                    return jsonify({'error': f'Campo requerido faltante: {field}'}), 400
            
            ticket_data = zoho_api.create_ticket(
                subject=data['subject'],
                description=data['description'],
                contact_email=data['contact_email'],
                priority=data['priority'],
                department_id=data.get('department_id'),
                custom_fields=data.get('custom_fields'),
                external_id=data.get('external_id')
            )
            
            return jsonify({
                'success': True,
                'ticket_id': ticket_data.get('id'),
                'ticket_number': ticket_data.get('ticketNumber'),
                'message': 'Ticket creado exitosamente'
            }), 201
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @zoho_bp.route('/api/tickets', methods=['GET'])
    def api_get_tickets():
        """API endpoint para obtener tickets"""
        try:
            status = request.args.get('status')
            email = request.args.get('email')
            external_id = request.args.get('external_id')
            limit = int(request.args.get('limit', 100))
            
            tickets = zoho_api.get_tickets(
                limit=limit,
                status=status, 
                email=email, 
                external_id=external_id
            )
            
            return jsonify({
                'success': True,
                'tickets': tickets,
                'count': len(tickets)
            }), 200
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return zoho_bp

# Función de utilidad para crear tickets desde otros módulos
def create_ticket_from_external_system(subject, description, contact_email, priority, 
                                     external_id=None, department_id=None, custom_fields=None):
    """
    Función de utilidad para crear tickets desde otros sistemas
    
    Args:
        subject: Asunto del ticket
        description: Descripción del ticket
        contact_email: Email del contacto
        priority: Prioridad (Low, Medium, High, Urgent)
        external_id: ID externo para asociar con tu sistema
        department_id: ID del departamento (opcional)
        custom_fields: Campos personalizados adicionales
    
    Returns:
        dict: Datos del ticket creado
    """
    try:
        zoho_api = ZohoDeskAPI()
        ticket_data = zoho_api.create_ticket(
            subject=subject,
            description=description,
            contact_email=contact_email,
            priority=priority,
            department_id=department_id,
            custom_fields=custom_fields,
            external_id=external_id
        )
        return ticket_data
    except Exception as e:
        raise Exception(f"Error creando ticket: {str(e)}")

# Función para obtener tickets asociados a un ID externo
def get_tickets_by_external_id(external_id, status=None):
    """
    Obtiene tickets asociados a un ID externo específico
    
    Args:
        external_id: ID externo para filtrar
        status: Estado del ticket (opcional)
    
    Returns:
        list: Lista de tickets
    """
    try:
        zoho_api = ZohoDeskAPI()
        tickets = zoho_api.get_tickets(external_id=external_id, status=status)
        return tickets
    except Exception as e:
        raise Exception(f"Error obteniendo tickets: {str(e)}") 