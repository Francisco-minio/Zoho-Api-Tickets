"""
Ejemplo de integración del sistema de tickets de Zoho Desk
en un sistema Flask existente
"""

from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from zoho_desk_integration import create_zoho_desk_blueprint, create_ticket_from_external_system, get_tickets_by_external_id

# Configuración de tu aplicación Flask existente
app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu-secret-key-aqui'

# Simular un modelo de usuario/cliente de tu sistema
class User:
    def __init__(self, id, name, email):
        self.id = id
        self.name = name
        self.email = email

# Simular base de datos de usuarios
users_db = {
    1: User(1, "Juan Pérez", "juan@ejemplo.com"),
    2: User(2, "María García", "maria@ejemplo.com"),
    3: User(3, "Carlos López", "carlos@ejemplo.com")
}

# Simular base de datos de órdenes/pedidos
orders_db = {
    1001: {"id": 1001, "user_id": 1, "status": "pending", "description": "Orden de productos electrónicos"},
    1002: {"id": 1002, "user_id": 2, "status": "completed", "description": "Orden de ropa"},
    1003: {"id": 1003, "user_id": 3, "status": "cancelled", "description": "Orden cancelada"}
}

# ============================================================================
# RUTAS DE TU SISTEMA EXISTENTE
# ============================================================================

@app.route('/')
def index():
    """Página principal de tu sistema"""
    return render_template('index.html', users=users_db.values(), orders=orders_db.values())

@app.route('/users/<int:user_id>')
def user_detail(user_id):
    """Detalle de usuario"""
    user = users_db.get(user_id)
    if not user:
        flash('Usuario no encontrado', 'error')
        return redirect(url_for('index'))
    
    # Obtener tickets asociados a este usuario
    try:
        user_tickets = get_tickets_by_external_id(f"user_{user_id}")
    except Exception as e:
        user_tickets = []
        flash(f'Error obteniendo tickets: {str(e)}', 'error')
    
    return render_template('user_detail.html', user=user, tickets=user_tickets)

@app.route('/orders/<int:order_id>')
def order_detail(order_id):
    """Detalle de orden"""
    order = orders_db.get(order_id)
    if not order:
        flash('Orden no encontrada', 'error')
        return redirect(url_for('index'))
    
    user = users_db.get(order['user_id'])
    
    # Obtener tickets asociados a esta orden
    try:
        order_tickets = get_tickets_by_external_id(f"order_{order_id}")
    except Exception as e:
        order_tickets = []
        flash(f'Error obteniendo tickets: {str(e)}', 'error')
    
    return render_template('order_detail.html', order=order, user=user, tickets=order_tickets)

# ============================================================================
# INTEGRACIÓN CON ZOHO DESK
# ============================================================================

@app.route('/create-ticket/<string:entity_type>/<int:entity_id>', methods=['GET', 'POST'])
def create_ticket_for_entity(entity_type, entity_id):
    """Crear ticket para una entidad específica (usuario u orden)"""
    
    if entity_type == 'user':
        entity = users_db.get(entity_id)
        external_id = f"user_{entity_id}"
        entity_name = f"Usuario {entity.name}" if entity else "Usuario"
    elif entity_type == 'order':
        entity = orders_db.get(entity_id)
        external_id = f"order_{entity_id}"
        entity_name = f"Orden {entity_id}" if entity else "Orden"
    else:
        flash('Tipo de entidad no válido', 'error')
        return redirect(url_for('index'))
    
    if not entity:
        flash('Entidad no encontrada', 'error')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            subject = request.form.get('subject')
            description = request.form.get('description')
            priority = request.form.get('priority', 'Medium')
            
            # Email del usuario
            if entity_type == 'user':
                contact_email = entity.email
            else:  # order
                user = users_db.get(entity['user_id'])
                contact_email = user.email if user else "cliente@ejemplo.com"
            
            # Crear ticket
            ticket_data = create_ticket_from_external_system(
                subject=subject,
                description=f"{description}\n\nAsociado a: {entity_name}",
                contact_email=contact_email,
                priority=priority,
                external_id=external_id,
                custom_fields={
                    "cf": {
                        "entity_type": entity_type,
                        "entity_id": str(entity_id),
                        "entity_name": entity_name
                    }
                }
            )
            
            flash(f'¡Ticket creado exitosamente! ID: {ticket_data.get("id")}', 'success')
            
            # Redirigir según el tipo de entidad
            if entity_type == 'user':
                return redirect(url_for('user_detail', user_id=entity_id))
            else:
                return redirect(url_for('order_detail', order_id=entity_id))
                
        except Exception as e:
            flash(f'Error creando ticket: {str(e)}', 'error')
    
    return render_template('create_ticket_form.html', 
                         entity_type=entity_type, 
                         entity_id=entity_id, 
                         entity=entity)

# ============================================================================
# API ENDPOINTS PARA INTEGRACIÓN PROGRAMÁTICA
# ============================================================================

@app.route('/api/tickets/create', methods=['POST'])
def api_create_ticket():
    """API para crear tickets programáticamente"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No se proporcionaron datos'}), 400
        
        # Validar campos requeridos
        required_fields = ['subject', 'description', 'contact_email', 'priority']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Campo requerido faltante: {field}'}), 400
        
        # Crear ticket
        ticket_data = create_ticket_from_external_system(
            subject=data['subject'],
            description=data['description'],
            contact_email=data['contact_email'],
            priority=data['priority'],
            external_id=data.get('external_id'),
            department_id=data.get('department_id'),
            custom_fields=data.get('custom_fields')
        )
        
        return jsonify({
            'success': True,
            'ticket_id': ticket_data.get('id'),
            'ticket_number': ticket_data.get('ticketNumber'),
            'message': 'Ticket creado exitosamente'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tickets/<string:external_id>')
def api_get_tickets_by_external_id(external_id):
    """API para obtener tickets por ID externo"""
    try:
        status = request.args.get('status')
        tickets = get_tickets_by_external_id(external_id, status)
        
        return jsonify({
            'success': True,
            'external_id': external_id,
            'tickets': tickets,
            'count': len(tickets)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================================
# INTEGRACIÓN DEL BLUEPRINT DE ZOHO DESK
# ============================================================================

# Crear el blueprint de Zoho Desk
zoho_blueprint = create_zoho_desk_blueprint(
    url_prefix='/support',  # Prefijo personalizado
    custom_fields={
        "cf": {
            "source": "sistema_principal",
            "integration_version": "1.0"
        }
    }
)

# Registrar el blueprint en la aplicación
app.register_blueprint(zoho_blueprint)

# ============================================================================
# EJEMPLO DE USO EN FUNCIONES DE TU SISTEMA
# ============================================================================

def create_support_ticket_for_order(order_id, issue_description):
    """Función de ejemplo: crear ticket de soporte para una orden"""
    try:
        order = orders_db.get(order_id)
        if not order:
            raise Exception("Orden no encontrada")
        
        user = users_db.get(order['user_id'])
        if not user:
            raise Exception("Usuario no encontrado")
        
        # Crear ticket automáticamente
        ticket_data = create_ticket_from_external_system(
            subject=f"Problema con Orden #{order_id}",
            description=f"""
Problema reportado con la orden #{order_id}.

Descripción del problema: {issue_description}

Detalles de la orden:
- Usuario: {user.name} ({user.email})
- Estado: {order['status']}
- Descripción: {order['description']}

Este ticket fue creado automáticamente por el sistema.
            """,
            contact_email=user.email,
            priority='Medium',
            external_id=f"order_{order_id}",
            custom_fields={
                "cf": {
                    "order_id": str(order_id),
                    "user_id": str(user.id),
                    "auto_created": "true"
                }
            }
        )
        
        return ticket_data
        
    except Exception as e:
        print(f"Error creando ticket para orden {order_id}: {str(e)}")
        raise

def create_user_support_ticket(user_id, subject, description):
    """Función de ejemplo: crear ticket de soporte para un usuario"""
    try:
        user = users_db.get(user_id)
        if not user:
            raise Exception("Usuario no encontrado")
        
        # Crear ticket
        ticket_data = create_ticket_from_external_system(
            subject=subject,
            description=description,
            contact_email=user.email,
            priority='Medium',
            external_id=f"user_{user_id}",
            custom_fields={
                "cf": {
                    "user_id": str(user_id),
                    "user_name": user.name
                }
            }
        )
        
        return ticket_data
        
    except Exception as e:
        print(f"Error creando ticket para usuario {user_id}: {str(e)}")
        raise

# ============================================================================
# EJEMPLO DE USO
# ============================================================================

if __name__ == '__main__':
    # Ejemplo de uso de las funciones
    print("=== Ejemplo de integración ===")
    
    # Crear ticket para una orden
    try:
        ticket = create_support_ticket_for_order(1001, "Producto defectuoso")
        print(f"Ticket creado para orden 1001: {ticket.get('id')}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Crear ticket para un usuario
    try:
        ticket = create_user_support_ticket(1, "Problema de acceso", "No puedo acceder a mi cuenta")
        print(f"Ticket creado para usuario 1: {ticket.get('id')}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Iniciar la aplicación
    app.run(debug=True, port=5000) 