"""
Script de prueba para verificar la integración del módulo de Zoho Desk
"""

from zoho_desk_integration import (
    ZohoDeskAPI, 
    create_ticket_from_external_system, 
    get_tickets_by_external_id
)
import json

def test_basic_integration():
    """Prueba básica de integración"""
    print("🧪 Probando integración básica...")
    print("=" * 50)
    
    try:
        # 1. Probar conexión con la API
        print("1️⃣ Probando conexión con Zoho Desk API...")
        zoho_api = ZohoDeskAPI()
        
        # Obtener departamentos
        departments = zoho_api.get_departments()
        print(f"✅ Conexión exitosa. Departamentos disponibles: {len(departments)}")
        
        # 2. Probar creación de ticket
        print("\n2️⃣ Probando creación de ticket...")
        ticket_data = create_ticket_from_external_system(
            subject="Ticket de prueba - Integración",
            description="Este es un ticket de prueba para verificar la integración del módulo.",
            contact_email="franciscominiobackupcode@gmail.com",
            priority="Medium",
            external_id="test_integration_001",
            custom_fields={
                "cf": {
                    "test_type": "integration",
                    "source": "test_script",
                    "version": "1.0"
                }
            }
        )
        
        print(f"✅ Ticket creado exitosamente!")
        print(f"   ID: {ticket_data.get('id')}")
        print(f"   Número: {ticket_data.get('ticketNumber')}")
        print(f"   Asunto: {ticket_data.get('subject')}")
        
        # 3. Probar obtención de tickets por external_id
        print("\n3️⃣ Probando obtención de tickets por external_id...")
        tickets = get_tickets_by_external_id("test_integration_001")
        print(f"✅ Tickets encontrados: {len(tickets)}")
        
        for ticket in tickets:
            print(f"   - Ticket {ticket.get('ticketNumber')}: {ticket.get('subject')}")
        
        print("\n🎉 ¡Todas las pruebas pasaron exitosamente!")
        return True
        
    except Exception as e:
        print(f"❌ Error en la prueba: {str(e)}")
        return False

def test_custom_fields():
    """Prueba de campos personalizados"""
    print("\n🧪 Probando campos personalizados...")
    print("=" * 50)
    
    try:
        # Crear ticket con campos personalizados complejos
        ticket_data = create_ticket_from_external_system(
            subject="Ticket con campos personalizados",
            description="Prueba de campos personalizados avanzados",
            contact_email="franciscominiobackupcode@gmail.com",
            priority="High",
            external_id="test_custom_fields_001",
            custom_fields={
                "cf": {
                    "user_id": "12345",
                    "user_name": "Juan Pérez",
                    "order_id": "67890",
                    "product_id": "ABC123",
                    "product_name": "Laptop Dell XPS",
                    "warranty_status": "active",
                    "purchase_date": "2025-01-15",
                    "source": "ecommerce_system",
                    "integration_version": "2.0",
                    "auto_created": "false"
                }
            }
        )
        
        print(f"✅ Ticket con campos personalizados creado!")
        print(f"   ID: {ticket_data.get('id')}")
        print(f"   Número: {ticket_data.get('ticketNumber')}")
        
        # Verificar que los campos personalizados se guardaron
        tickets = get_tickets_by_external_id("test_custom_fields_001")
        if tickets:
            custom_fields = tickets[0].get('cf', {})
            print(f"   Campos personalizados guardados: {len(custom_fields)}")
            for key, value in custom_fields.items():
                print(f"     {key}: {value}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en prueba de campos personalizados: {str(e)}")
        return False

def test_error_handling():
    """Prueba de manejo de errores"""
    print("\n🧪 Probando manejo de errores...")
    print("=" * 50)
    
    try:
        # Probar con email inválido
        print("1️⃣ Probando con email inválido...")
        try:
            create_ticket_from_external_system(
                subject="Test error handling",
                description="Test",
                contact_email="invalid-email",
                priority="Low",
                external_id="test_error_001"
            )
            print("⚠️ No se detectó error con email inválido")
        except Exception as e:
            print(f"✅ Error detectado correctamente: {str(e)}")
        
        # Probar con datos faltantes
        print("\n2️⃣ Probando con datos faltantes...")
        try:
            create_ticket_from_external_system(
                subject="",  # Asunto vacío
                description="Test",
                contact_email="test@example.com",
                priority="Low",
                external_id="test_error_002"
            )
            print("⚠️ No se detectó error con asunto vacío")
        except Exception as e:
            print(f"✅ Error detectado correctamente: {str(e)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en prueba de manejo de errores: {str(e)}")
        return False

def test_api_methods():
    """Prueba de métodos de la API"""
    print("\n🧪 Probando métodos de la API...")
    print("=" * 50)
    
    try:
        zoho_api = ZohoDeskAPI()
        
        # Probar obtención de estados
        print("1️⃣ Probando obtención de estados...")
        statuses = zoho_api.get_ticket_statuses()
        print(f"✅ Estados disponibles: {statuses}")
        
        # Probar búsqueda de tickets por email
        print("\n2️⃣ Probando búsqueda por email...")
        tickets = zoho_api.get_tickets(email="franciscominiobackupcode@gmail.com", limit=5)
        print(f"✅ Tickets encontrados por email: {len(tickets)}")
        
        # Probar filtrado por estado
        print("\n3️⃣ Probando filtrado por estado...")
        open_tickets = zoho_api.get_tickets(status="Open", limit=5)
        print(f"✅ Tickets abiertos: {len(open_tickets)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en prueba de métodos API: {str(e)}")
        return False

def main():
    """Función principal de pruebas"""
    print("🚀 Iniciando pruebas de integración del módulo Zoho Desk")
    print("=" * 60)
    
    tests = [
        ("Integración básica", test_basic_integration),
        ("Campos personalizados", test_custom_fields),
        ("Manejo de errores", test_error_handling),
        ("Métodos de API", test_api_methods)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 Ejecutando: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Error ejecutando {test_name}: {str(e)}")
            results.append((test_name, False))
    
    # Resumen de resultados
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE PRUEBAS")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASÓ" if result else "❌ FALLÓ"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Resultado: {passed}/{total} pruebas pasaron")
    
    if passed == total:
        print("🎉 ¡Todas las pruebas pasaron! El módulo está listo para usar.")
        print("\n📋 Próximos pasos:")
        print("   1. Copia zoho_desk_integration.py a tu proyecto")
        print("   2. Configura las variables de entorno")
        print("   3. Importa y usa las funciones según la guía")
        print("   4. ¡Disfruta de tu sistema de tickets integrado!")
    else:
        print("⚠️ Algunas pruebas fallaron. Revisa los errores antes de usar el módulo.")
    
    return passed == total

if __name__ == "__main__":
    main() 