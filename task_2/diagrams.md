### Диаграмма контейнеров

```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

title C4 Container Diagram — «Тёплый дом» (To-Be)

Person(user, "Пользователь", "Владелец дома, управляет устройствами через мобильное или веб-приложение в режиме самообслуживания")
System_Ext(partner_device, "Партнёрские устройства", "Датчики, реле, камеры сторонних производителей, подключаемые по стандартным протоколам (MQTT, Zigbee, HTTP)")

System_Boundary(smart_home, "Экосистема «Тёплый дом»") {
    Container(mobile_app, "Мобильное/Веб-приложение", "React/Vue", "Интерфейс для управления устройствами, настройки сценариев и просмотра телеметрии")
    
    Container(api_gateway, "API Gateway", "Go / Nginx", "Единая точка входа, маршрутизация, аутентификация и rate limiting")
    
    Container(identity_svc, "Identity & Access Service", "Go", "Управление пользователями, правами доступа и сессиями")
    ContainerDb(identity_db, "Identity DB", "PostgreSQL", "Хранение учётных записей и токенов")
    
    Container(device_svc, "Device Management Service", "Go", "Реестр устройств, управление состоянием и командами")
    ContainerDb(device_db, "Device DB", "PostgreSQL", "Хранение метаданных устройств, их типов и привязки к домам")
    
    Container(telemetry_svc, "Telemetry Service", "Go", "Приём, валидация и агрегация потоковых данных с устройств")
    ContainerDb(telemetry_db, "Telemetry DB", "TimescaleDB (PostgreSQL)", "Оптимизированное хранение временных рядов телеметрии")
    
    Container(scenario_svc, "Automation Service", "Go", "Движок пользовательских сценариев и правил")
    ContainerDb(scenario_db, "Scenario DB", "PostgreSQL / Redis", "Хранение правил и быстрых состояний")
    
    ContainerQueue(message_broker, "Message Broker", "RabbitMQ / Kafka", "Асинхронная шина событий для команд и телеметрии")
}

Rel(user, mobile_app, "Управляет устройствами, просматривает данные", "HTTPS")
Rel(mobile_app, api_gateway, "REST API запросы", "HTTPS")
Rel(api_gateway, identity_svc, "Проверка токена", "gRPC/HTTP")
Rel(api_gateway, device_svc, "Маршрутизация команд", "HTTP")
Rel(api_gateway, scenario_svc, "Запрос сценариев", "HTTP")

Rel(device_svc, identity_db, "Чтение прав доступа", "SQL")
Rel(device_svc, device_db, "CRUD операции с устройствами", "SQL")
Rel(device_svc, message_broker, "Публикация команд для устройств", "AMQP")

Rel(partner_device, message_broker, "Отправка телеметрии и статусов", "MQTT/AMQP")
Rel(message_broker, telemetry_svc, "Поток событий телеметрии", "AMQP")
Rel(telemetry_svc, telemetry_db, "Запись временных рядов", "SQL")

Rel(message_broker, scenario_svc, "События для триггеров автоматизации", "AMQP")
Rel(scenario_svc, message_broker, "Публикация команд по триггерам", "AMQP")

@enduml
```

### Диаграмма компонентов для микросервиса Device Management Service

```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Component.puml

title C4 Component Diagram — Device Management Service

Container_Boundary(device_svc, "Device Management Service") {
    Component(device_api, "Device REST API", "Go (Gin/Echo)", "Обработка HTTP-запросов от API Gateway (создание, получение, обновление устройств)")
    Component(pairing_manager, "Pairing Manager", "Go", "Логика подключения: генерация кодов сопряжения, валидация серийных номеров")
    Component(command_handler, "Command Handler", "Go", "Валидация и формирование команд для устройств (вкл/выкл, настройка)")
    Component(event_publisher, "Event Publisher", "Go", "Отправка асинхронных событий (DeviceCreated, CommandSent) в Message Broker")
    ComponentDb(device_repo, "Device Repository", "Go (pgx)", "Интерфейс доступа к данным для CRUD-операций")
}

System_Ext(api_gateway, "API Gateway")
System_Ext(message_broker, "Message Broker (RabbitMQ)")
ContainerDb(device_db, "Device DB", "PostgreSQL")

Rel(api_gateway, device_api, "REST запросы", "HTTPS")
Rel(device_api, pairing_manager, "Делегирует логику сопряжения")
Rel(device_api, command_handler, "Делегирует обработку команд")
Rel(device_api, device_repo, "Чтение/запись метаданных", "SQL")
Rel(pairing_manager, device_repo, "Сохранение нового устройства", "SQL")
Rel(command_handler, event_publisher, "Передаёт команду для публикации")
Rel(event_publisher, message_broker, "Публикация события", "AMQP")
Rel(device_repo, device_db, "Хранение данных", "SQL")

@enduml
```

### Диаграмма компонентов для микросервиса Telemetry Service

```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Component.puml

title C4 Component Diagram — Telemetry Service

Container_Boundary(telemetry_svc, "Telemetry Service") {
    Component(telemetry_consumer, "Telemetry Consumer", "Go", "Подписка на топик телеметрии в Message Broker")
    Component(data_validator, "Data Validator", "Go", "Проверка формата, диапазонов и целостности входящих данных")
    Component(aggregator, "Data Aggregator", "Go", "Пакетная обработка и усреднение данных для оптимизации записи")
    ComponentDb(telemetry_repo, "Telemetry Repository", "Go", "Интерфейс для пакетной вставки данных в БД временных рядов")
}

System_Ext(message_broker, "Message Broker (RabbitMQ)")
ContainerDb(telemetry_db, "Telemetry DB", "TimescaleDB")

Rel(message_broker, telemetry_consumer, "Поток событиий телеметрии", "AMQP")
Rel(telemetry_consumer, data_validator, "Передача сырых данных")
Rel(data_validator, aggregator, "Передача валидных данных")
Rel(aggregator, telemetry_repo, "Пакетная запись", "SQL")
Rel(telemetry_repo, telemetry_db, "Хранение временных рядов", "SQL")

@enduml
```

### Диаграмма последовательности для сценария: пользователь удалённо включает отопление

```plantuml
@startuml
autonumber

actor User as "Пользователь"
participant "Mobile App" as App
participant "API Gateway" as Gateway
participant "Device Management Service" as DeviceSvc
participant "Message Broker" as Broker
participant "Партнёрское устройство\n(Датчик/Реле)" as Device
participant "Telemetry Service" as TelemetrySvc

User -> App: Нажимает "Включить отопление"
App -> Gateway: POST /api/v1/devices/{id}/command\n{ "action": "turn_on" }
Gateway -> DeviceSvc: Проверка токена и маршрутизация запроса
DeviceSvc -> DeviceSvc: Валидация команды и прав доступа
DeviceSvc -> DeviceSvc: Обновление ожидаемого состояния в БД (status='pending')
DeviceSvc -> Broker: Публикация события DeviceCommand\n(topic: commands.heating)
DeviceSvc --> Gateway: 202 Accepted (Команда принята в обработку)
Gateway --> App: 202 Accepted
App --> User: Отображение статуса "Выполняется..."

Broker -> Device: Доставка команды (через MQTT/HTTP webhook)
Device -> Device: Физическое включение реле отопления
Device -> Broker: Публикация события DeviceStatusChanged\n(topic: telemetry.status, payload: {status: "on", temp: 21.5})

Broker -> TelemetrySvc: Потребление события телеметрии
TelemetrySvc -> TelemetrySvc: Валидация и запись в TimescaleDB
TelemetrySvc --> Broker: Подтверждение обработки (Ack)

App -> Gateway: WebSocket / Polling обновления состояния
Gateway -> DeviceSvc: GET /api/v1/devices/{id}/state
DeviceSvc --> App: { "status": "on", "temperature": 21.5 }
App --> User: Интерфейс обновлён: "Отопление включено, 21.5°C"

@enduml
```