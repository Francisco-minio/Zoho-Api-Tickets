# 🚀 Sistema de Tickets Zoho Desk - Flask

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-2.2.5-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Sistema completo de gestión de tickets integrado con Zoho Desk API, desarrollado en Flask. Permite crear, gestionar y asociar tickets con entidades de tu sistema existente.

## ✨ Características

- 🔐 **Autenticación OAuth2** con Zoho Desk
- 🎫 **Gestión completa de tickets** (crear, listar, filtrar)
- 👥 **Gestión automática de contactos**
- 🔗 **Integración modular** para otros sistemas Flask
- 🌐 **API REST** para integración programática
- 📊 **Campos personalizados** para asociación con sistemas externos
- ⚡ **Manejo automático** de rate limiting y errores
- 📱 **Interfaz web moderna** con Bootstrap 5
- 🔄 **Blueprint Flask** para integración fácil

## 🏗️ Arquitectura

```
📁 Sistema de Tickets Zoho Desk/
├── 🎯 app.py                    # Aplicación Flask principal
├── 🔧 zoho_desk_integration.py  # Módulo de integración
├── 📚 example_integration.py    # Ejemplo de integración
├── 🧪 test_integration.py       # Script de pruebas
├── 📖 INTEGRATION_GUIDE.md      # Guía completa
├── 🎨 templates/                # Plantillas HTML
├── 📋 requirements.txt          # Dependencias
└── 📄 README.md                 # Documentación
```

## 🚀 Instalación Rápida

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/zoho-desk-tickets.git
cd zoho-desk-tickets
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno
```bash
# Crear archivo .env
ZOHO_CLIENT_ID=tu_client_id
ZOHO_CLIENT_SECRET=tu_client_secret
ZOHO_REFRESH_TOKEN=tu_refresh_token
ZOHO_ORG_ID=tu_org_id
```

### 4. Ejecutar la aplicación
```bash
python app.py
```

🌐 **Accede a:** http://localhost:5001

## 🔧 Integración en Otros Sistemas

### Opción 1: Integración Simple
```python
from zoho_desk_integration import create_ticket_from_external_system

# Crear ticket desde tu código
ticket = create_ticket_from_external_system(
    subject="Problema reportado",
    description="Descripción del problema",
    contact_email="cliente@ejemplo.com",
    priority="Medium",
    external_id="user_123"  # ID de tu sistema
)
```

### Opción 2: Blueprint Flask
```python
from zoho_desk_integration import create_zoho_desk_blueprint

# Crear y registrar el blueprint
zoho_blueprint = create_zoho_desk_blueprint(
    url_prefix='/support',
    custom_fields={"cf": {"source": "tu_sistema"}}
)
app.register_blueprint(zoho_blueprint)
```

### Opción 3: API REST
```bash
# Crear ticket
POST /support/api/create
{
    "subject": "Problema reportado",
    "description": "Descripción",
    "contact_email": "cliente@ejemplo.com",
    "priority": "Medium",
    "external_id": "user_123"
}

# Obtener tickets
GET /support/api/tickets?external_id=user_123
```

## 📚 Documentación

- **[Guía de Integración](INTEGRATION_GUIDE.md)** - Guía completa paso a paso
- **[Ejemplo de Integración](example_integration.py)** - Código funcional completo
- **[Script de Pruebas](test_integration.py)** - Verificación del sistema

## 🎯 Casos de Uso

### E-commerce
```python
# Ticket asociado a una orden
ticket = create_ticket_from_external_system(
    subject=f"Problema con Orden #{order_id}",
    description=issue_description,
    contact_email=user.email,
    priority="Medium",
    external_id=f"order_{order_id}",
    custom_fields={
        "cf": {
            "order_id": str(order_id),
            "user_id": str(user.id),
            "product_id": str(product.id)
        }
    }
)
```

### Sistema de Usuarios
```python
# Ticket asociado a un usuario
ticket = create_ticket_from_external_system(
    subject="Problema de acceso",
    description="No puedo acceder a mi cuenta",
    contact_email=user.email,
    priority="High",
    external_id=f"user_{user.id}",
    custom_fields={
        "cf": {
            "user_id": str(user.id),
            "user_name": user.name,
            "account_type": user.account_type
        }
    }
)
```

## 🛠️ Configuración de Zoho Desk

### 1. Crear aplicación en Zoho
1. Ve a [Zoho Developer Console](https://api-console.zoho.com/)
2. Crea una nueva aplicación
3. Configura los scopes necesarios:
   - `Desk.tickets.ALL`
   - `Desk.basic.READ`
   - `Desk.basic.CREATE`
   - `Desk.contacts.READ`
   - `Desk.contacts.CREATE`
   - `Desk.contacts.UPDATE`
   - `Desk.search.READ`

### 2. Obtener credenciales
1. Client ID y Client Secret de tu aplicación
2. Refresh Token (usando el código de autorización)
3. Organization ID de tu cuenta Zoho Desk

## 🧪 Pruebas

```bash
# Ejecutar pruebas de integración
python test_integration.py

# Verificar token
python check_token.py

# Prueba final del sistema
python final_test.py
```

## 📊 Estado del Proyecto

- ✅ **Sistema principal** - Completamente funcional
- ✅ **Integración modular** - Lista para usar
- ✅ **API REST** - Implementada y probada
- ✅ **Documentación** - Completa con ejemplos
- ✅ **Manejo de errores** - Robusto y confiable
- ✅ **Rate limiting** - Automático
- ✅ **Campos personalizados** - Flexibles

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## 🆘 Soporte

- 📧 **Email:** tu-email@ejemplo.com
- 🐛 **Issues:** [GitHub Issues](https://github.com/tu-usuario/zoho-desk-tickets/issues)
- 📖 **Documentación:** [Guía de Integración](INTEGRATION_GUIDE.md)

## 🙏 Agradecimientos

- [Zoho Desk API](https://desk.zoho.com/developer/docs) por la documentación
- [Flask](https://flask.palletsprojects.com/) por el framework web
- [Bootstrap](https://getbootstrap.com/) por el diseño responsive

---

⭐ **¡Si te gusta este proyecto, dale una estrella en GitHub!** 