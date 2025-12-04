graph TD
    Start([START]) --> Invoicing[invoicing<br/>Generate Invoice<br/>from Event]
    Invoicing --> FraudDetection[fraud_detection<br/>Analyze Fraud<br/>Risk Score]
    FraudDetection --> Finalize[finalize<br/>Make Decision<br/>Set Status]
    Finalize --> End([END])
    
    Invoicing -.->|Uses| Ollama1[Ollama Llama3<br/>Invoice Generation]
    FraudDetection -.->|Uses| Ollama2[Ollama Llama3<br/>Fraud Analysis]
    
    style Start fill:#90EE90,stroke:#333,stroke-width:2px
    style End fill:#FFB6C1,stroke:#333,stroke-width:2px
    style Invoicing fill:#87CEEB,stroke:#333,stroke-width:2px
    style FraudDetection fill:#FFA500,stroke:#333,stroke-width:2px
    style Finalize fill:#DDA0DD,stroke:#333,stroke-width:2px
    style Ollama1 fill:#E6E6FA,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    style Ollama2 fill:#E6E6FA,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
