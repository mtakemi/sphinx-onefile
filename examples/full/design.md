# Design

## Sequence

```{uml}
@startuml
actor User
participant "Web front end" as web
participant "API server" as api
database DB
User -> web : operate the screen
web -> api : REST call
api -> DB : SQL
DB --> api : result
api --> web : JSON
web --> User : display
@enduml
```

## State transitions

```{uml}
@startuml
[*] --> Accepted
Accepted --> Processing : start
Processing --> Completed : success
Processing --> Error : failure
Error --> Processing : retry
Completed --> [*]
@enduml
```

## Overview

A description with icons: {fa}`cog` settings, {fa}`warning` caution.
