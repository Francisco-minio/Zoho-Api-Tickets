# Sistema de Tickets Zoho Desk

Un minisistema web desarrollado en Flask para crear y gestionar tickets de soporte utilizando la API de Zoho Desk.

## 🚀 Características

- ✅ Creación de tickets con validación de formularios
- ✅ Integración completa con Zoho Desk API
- ✅ Gestión de prioridades (Baja, Media, Alta, Urgente)
- ✅ Asignación de departamentos
- ✅ Interfaz moderna y responsive con Bootstrap 5
- ✅ Listado de tickets existentes
- ✅ Validación de formularios en tiempo real
- ✅ Mensajes de confirmación y error

## 📋 Requisitos Previos

- Python 3.7 o superior
- Cuenta de Zoho Desk con acceso a la API
- Credenciales de la API de Zoho Desk

## 🛠️ Instalación

1. **Clonar o descargar el proyecto**
   ```bash
   git clone <url-del-repositorio>
   cd sistema-tickets-zoho
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   ```bash
   cp env.example .env
   ```
   
   Edita el archivo `.env` con tus credenciales de Zoho Desk:
   ```env
   SECRET_KEY=tu-secret-key-aqui
   ZOHO_ORG_ID=tu-org-id-aqui
   ZOHO_CLIENT_ID=tu-client-id-aqui
   ZOHO_CLIENT_SECRET=tu-client-secret-aqui
   ZOHO_REFRESH_TOKEN=tu-refresh-token-aqui
   ```

5. **Ejecutar la aplicación**
   ```bash
   python app.py
   ```

6. **Acceder a la aplicación**
   Abre tu navegador y ve a: `http://localhost:5000`

## 🔧 Configuración de Zoho Desk API

### 1. Crear una aplicación en Zoho Developer Console

1. Ve a [Zoho Developer Console](https://api-console.zoho.com/)
2. Crea una nueva aplicación
3. Selecciona "Self-Client" como tipo de aplicación
4. Configura los scopes necesarios:
   - `Desk.tickets.READ`
   - `Desk.tickets.CREATE`
   - `Desk.tickets.UPDATE`
   - `Desk.departments.READ`

### 2. Obtener las credenciales

1. **Client ID y Client Secret**: Se muestran en la página de tu aplicación
2. **Org ID**: Encuéntralo en la URL de tu portal de Zoho Desk
3. **Refresh Token**: Genera uno usando el Client ID y Client Secret

### 3. Generar Refresh Token

```bash
curl -X POST "https://accounts.zoho.com/oauth/v2/token" \
  -d "code=TU_AUTHORIZATION_CODE" \
  -d "client_id=TU_CLIENT_ID" \
  -d "client_secret=TU_CLIENT_SECRET" \
  -d "redirect_uri=TU_REDIRECT_URI" \
  -d "grant_type=authorization_code"
```

## 📁 Estructura del Proyecto

```
sistema-tickets-zoho/
├── app.py                 # Aplicación principal Flask
├── forms.py              # Formularios con WTForms
├── requirements.txt      # Dependencias de Python
├── env.example          # Ejemplo de variables de entorno
├── README.md            # Este archivo
├── templates/           # Plantillas HTML
│   ├── base.html        # Template base
│   ├── index.html       # Página principal
│   ├── create_ticket.html # Formulario de creación
│   └── tickets.html     # Lista de tickets
└── static/              # Archivos estáticos
    └── css/             # Estilos CSS
```

## 🎯 Uso

### Crear un Ticket

1. Ve a la página principal
2. Haz clic en "Nuevo Ticket"
3. Completa el formulario:
   - **Asunto**: Descripción breve del problema
   - **Descripción**: Detalles completos del problema
   - **Email**: Email de contacto
   - **Prioridad**: Nivel de urgencia
   - **Departamento**: Departamento específico (opcional)
4. Haz clic en "Crear Ticket"

### Ver Tickets Existentes

1. Ve a "Ver Tickets" en el menú
2. Revisa la lista de tickets creados
3. Haz clic en el ícono de ojo para ver detalles
4. Haz clic en el ícono de enlace para abrir en Zoho Desk

## 🔒 Seguridad

- Las credenciales se almacenan en variables de entorno
- Validación de formularios en el servidor
- Protección CSRF con Flask-WTF
- Secret key configurable

## 🐛 Solución de Problemas

### Error de autenticación
- Verifica que las credenciales en `.env` sean correctas
- Asegúrate de que el refresh token no haya expirado

### Error al crear ticket
- Verifica que el Org ID sea correcto
- Confirma que tienes permisos para crear tickets

### Error de conexión
- Verifica tu conexión a internet
- Confirma que la API de Zoho Desk esté disponible

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📞 Soporte

Si tienes problemas o preguntas:

1. Revisa la documentación de la [API de Zoho Desk](https://desk.zoho.com/support/APIDocument.do)
2. Verifica que todas las dependencias estén instaladas
3. Confirma que las variables de entorno estén configuradas correctamente

---

**Desarrollado con ❤️ usando Flask y la API de Zoho Desk** 