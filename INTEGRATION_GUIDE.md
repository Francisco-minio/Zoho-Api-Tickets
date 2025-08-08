# 🚀 Guía de Integración - Sistema de Tickets Zoho Desk

## 📋 Índice
1. [Estrategias de Integración](#estrategias-de-integración)
2. [Instalación y Configuración](#instalación-y-configuración)
3. [Integración como Blueprint](#integración-como-blueprint)
4. [Integración Programática](#integración-programática)
5. [API Endpoints](#api-endpoints)
6. [Ejemplos de Uso](#ejemplos-de-uso)
7. [Campos Personalizados](#campos-personalizados)
8. [Solución de Problemas](#solución-de-problemas)

---

## 🏗️ Estrategias de Integración

### **Opción 1: Blueprint (Recomendada)**
- Integra el sistema completo como un módulo independiente
- Mantiene las rutas separadas y organizadas
- Fácil de mantener y actualizar

### **Opción 2: Funciones Directas**
- Usa las funciones de utilidad directamente en tu código
- Mayor control sobre la integración
- Ideal para integraciones específicas

### **Opción 3: API REST**
- Expone endpoints REST para comunicación externa
- Permite integración desde cualquier sistema
- Ideal para microservicios

---

## ⚙️ Instalación y Configuración

### 1. Copiar archivos necesarios
```bash
# Copiar el módulo de integración
cp zoho_desk_integration.py /ruta/a/tu/proyecto/

# Copiar las plantillas (opcional)
cp -r templates/zoho_tickets/ /ruta/a/tu/proyecto/templates/
```

### 2. Instalar dependencias
```bash
pip install flask-wtf python-dotenv requests
```

### 3. Configurar variables de entorno
```bash
# En tu archivo .env
ZOHO_CLIENT_ID=tu_client_id
ZOHO_CLIENT_SECRET=tu_client_secret
ZOHO_REFRESH_TOKEN=tu_refresh_token
ZOHO_ORG_ID=tu_org_id
```

---

## 🔧 Integración como Blueprint

### Paso 1: Importar el módulo
```python
from zoho_desk_integration import create_zoho_desk_blueprint
```

### Paso 2: Crear el blueprint
```python
# Crear blueprint básico
zoho_blueprint = create_zoho_desk_blueprint(
    url_prefix='/support',  # Prefijo de URL
    custom_fields={
        "cf": {
            "source": "tu_sistema",
            "version": "1.0"
        }
    }
)
```

### Paso 3: Registrar en tu aplicación
```python
app = Flask(__name__)
app.register_blueprint(zoho_blueprint)
```

### Rutas disponibles:
- `/support/` - Página principal
- `/support/create` - Crear ticket
- `/support/list` - Lista de tickets
- `/support/api/create` - API para crear tickets
- `/support/api/tickets` - API para obtener tickets

---

## 💻 Integración Programática

### Función básica para crear tickets
```python
from zoho_desk_integration import create_ticket_from_external_system

# Crear ticket simple
ticket = create_ticket_from_external_system(
    subject="Problema reportado",
    description="Descripción del problema",
    contact_email="cliente@ejemplo.com",
    priority="Medium",
    external_id="user_123"  # ID de tu sistema
)
```

### Función para obtener tickets
```python
from zoho_desk_integration import get_tickets_by_external_id

# Obtener tickets de un usuario
tickets = get_tickets_by_external_id("user_123", status="Open")
```

---

## 🌐 API Endpoints

### Crear ticket via API
```bash
POST /support/api/create
Content-Type: application/json

{
    "subject": "Problema reportado",
    "description": "Descripción del problema",
    "contact_email": "cliente@ejemplo.com",
    "priority": "Medium",
    "external_id": "user_123",
    "custom_fields": {
        "cf": {
            "user_id": "123",
            "order_id": "456"
        }
    }
}
```

### Obtener tickets via API
```bash
GET /support/api/tickets?external_id=user_123&status=Open
```

---

## 📝 Ejemplos de Uso

### Ejemplo 1: Integración con sistema de usuarios
```python
@app.route('/users/<int:user_id>/create-ticket', methods=['POST'])
def create_user_ticket(user_id):
    user = get_user_by_id(user_id)  # Tu función
    
    ticket = create_ticket_from_external_system(
        subject=request.form['subject'],
        description=request.form['description'],
        contact_email=user.email,
        priority=request.form['priority'],
        external_id=f"user_{user_id}",
        custom_fields={
            "cf": {
                "user_id": str(user_id),
                "user_name": user.name
            }
        }
    )
    
    flash(f'Ticket creado: {ticket["id"]}')
    return redirect(url_for('user_detail', user_id=user_id))
```

### Ejemplo 2: Integración con sistema de órdenes
```python
@app.route('/orders/<int:order_id>/support')
def order_support(order_id):
    order = get_order_by_id(order_id)  # Tu función
    user = get_user_by_id(order.user_id)
    
    # Obtener tickets existentes
    tickets = get_tickets_by_external_id(f"order_{order_id}")
    
    return render_template('order_support.html', 
                         order=order, 
                         user=user, 
                         tickets=tickets)
```

### Ejemplo 3: Creación automática de tickets
```python
def handle_order_issue(order_id, issue_description):
    order = get_order_by_id(order_id)
    user = get_user_by_id(order.user_id)
    
    # Crear ticket automáticamente
    ticket = create_ticket_from_external_system(
        subject=f"Problema con Orden #{order_id}",
        description=f"""
Problema reportado: {issue_description}

Detalles de la orden:
- Usuario: {user.name}
- Email: {user.email}
- Estado: {order.status}
        """,
        contact_email=user.email,
        priority="Medium",
        external_id=f"order_{order_id}",
        custom_fields={
            "cf": {
                "order_id": str(order_id),
                "user_id": str(user.id),
                "auto_created": "true"
            }
        }
    )
    
    return ticket
```

---

## 🏷️ Campos Personalizados

### Estructura de campos personalizados
```python
custom_fields = {
    "cf": {
        # Campos estándar de Zoho
        "external_id": "user_123",
        "entity_type": "user",
        "entity_id": "123",
        
        # Campos específicos de tu sistema
        "user_name": "Juan Pérez",
        "order_id": "456",
        "product_id": "789",
        "auto_created": "true",
        
        # Metadatos
        "source": "tu_sistema",
        "version": "1.0",
        "created_at": "2025-08-07T10:00:00Z"
    }
}
```

### Ejemplo de uso
```python
# Crear ticket con campos personalizados
ticket = create_ticket_from_external_system(
    subject="Problema con producto",
    description="El producto no funciona correctamente",
    contact_email="cliente@ejemplo.com",
    priority="High",
    external_id="order_456",
    custom_fields={
        "cf": {
            "order_id": "456",
            "product_id": "789",
            "product_name": "Laptop Dell",
            "warranty_status": "active",
            "purchase_date": "2025-01-15"
        }
    }
)
```

---

## 🔍 Filtrado y Búsqueda

### Filtrar tickets por estado
```python
# Obtener tickets abiertos
open_tickets = get_tickets_by_external_id("user_123", status="Open")

# Obtener tickets cerrados
closed_tickets = get_tickets_by_external_id("user_123", status="Closed")
```

### Filtrar por email
```python
from zoho_desk_integration import ZohoDeskAPI

zoho_api = ZohoDeskAPI()
tickets = zoho_api.get_tickets(email="cliente@ejemplo.com")
```

---

## 🛠️ Solución de Problemas

### Error: Token expirado
```python
# El sistema maneja automáticamente la renovación de tokens
# Si persiste el error, verifica las credenciales en .env
```

### Error: Rate limiting
```python
# El sistema incluye manejo automático de rate limiting
# Espera 30 segundos y reintenta automáticamente
```

### Error: Campo personalizado no válido
```python
# Verifica que los campos personalizados estén en el formato correcto
custom_fields = {
    "cf": {
        "campo_valido": "valor"
    }
}
```

### Error: Contacto no encontrado
```python
# El sistema crea automáticamente contactos si no existen
# Asegúrate de proporcionar un email válido
```

---

## 📊 Monitoreo y Logs

### Habilitar logs detallados
```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Los logs mostrarán:
# - Tokens obtenidos
# - Peticiones a la API
# - Errores y reintentos
# - Tickets creados
```

### Verificar estado del sistema
```python
from zoho_desk_integration import ZohoDeskAPI

zoho_api = ZohoDeskAPI()

# Verificar conexión
try:
    departments = zoho_api.get_departments()
    print(f"Sistema conectado. Departamentos: {len(departments)}")
except Exception as e:
    print(f"Error de conexión: {e}")
```

---

## 🚀 Próximos Pasos

1. **Configura las credenciales** de Zoho Desk
2. **Prueba la integración** con el ejemplo básico
3. **Personaliza los campos** según tu sistema
4. **Implementa las funciones** en tu aplicación
5. **Configura el monitoreo** y logs
6. **Prueba en producción** con datos reales

---

## 📞 Soporte

Para problemas específicos:
1. Verifica las credenciales de Zoho Desk
2. Revisa los logs de la aplicación
3. Confirma que los campos personalizados son válidos
4. Verifica la conectividad a internet

¡Tu sistema de tickets está listo para integrarse! 🎉 