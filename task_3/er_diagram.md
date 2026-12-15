```plantuml
@startuml
skinparam linetype ortho
skinparam defaultFontName Arial

entity "User" as User {
    * id : UUID <<PK>>
    --
    * name : VARCHAR
    * email : VARCHAR <<UNIQUE>>
    password_hash : VARCHAR
    created_at : TIMESTAMP
}

entity "House" as House {
    * id : UUID <<PK>>
    --
    * user_id : UUID <<FK>>
    * name : VARCHAR
    address : VARCHAR
    created_at : TIMESTAMP
}

entity "DeviceType" as DeviceType {
    * id : UUID <<PK>>
    --
    * name : VARCHAR
    protocol : VARCHAR
}

entity "Device" as Device {
    * id : UUID <<PK>>
    --
    * house_id : UUID <<FK>>
    * device_type_id : UUID <<FK>>
    * serial_number : VARCHAR <<UNIQUE>>
    name : VARCHAR
    status : VARCHAR
    created_at : TIMESTAMP
}

entity "TelemetryData" as TelemetryData {
    * id : UUID <<PK>>
    --
    * device_id : UUID <<FK>>
    * timestamp : TIMESTAMP
    temperature : FLOAT
    humidity : FLOAT
    battery_level : INT
    metrics : JSONB
}

User ||--o{ House : "владеет (1:M)"
House ||--o{ Device : "содержит (1:M)"
DeviceType ||--o{ Device : "определяет тип (1:M)"
Device ||--o{ TelemetryData : "генерирует (1:M)"

@enduml
```