package net.fatimazahramassane.bank;
import java.util.*;
import java.util.concurrent.TimeUnit;
import org.springframework.context.annotation.*;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import tools.jackson.databind.ObjectMapper;

@Configuration
class Events {
    @Bean org.apache.kafka.clients.admin.NewTopic creditEventsTopic(){
        return TopicBuilder.name("credits.v1").partitions(1).replicas(1).build();
    }
}

@Profile("credit")
@org.springframework.stereotype.Service
class Publisher {
    private final JdbcClient db;
    private final KafkaTemplate<String,String> kafka;
    Publisher(JdbcClient db,KafkaTemplate<String,String> kafka){this.db=db;this.kafka=kafka;}

    @Scheduled(fixedDelay=1000)
    @Transactional(rollbackFor=Exception.class)
    public void publish() throws Exception {
        for(var row: db.sql("select * from outbox where not sent order by seq limit 25 for update").query().listOfRows()){
            kafka.send("credits.v1",row.get("reference").toString(),row.get("payload").toString()).get(15,TimeUnit.SECONDS);
            db.sql("update outbox set sent=true where seq=?").param(row.get("seq")).update();
        }
    }
}

abstract class Inbox {
    final JdbcClient db;
    final ObjectMapper json=new ObjectMapper();
    Inbox(JdbcClient db){this.db=db;}
    void store(String table,String payload){
        var event=json.readTree(payload);
        db.sql("insert into "+table+"(event_id,reference,customer_id,payload) values(?::uuid,?,?,?::jsonb) on conflict(event_id) do nothing")
            .params(event.get("eventId").asString(),event.get("reference").asString(),
                    event.get("customerId").asString(),payload).update();
    }
}

@Profile("audit")
@RestController
class Audit extends Inbox {
    Audit(JdbcClient db){super(db);}
    @Transactional
    @KafkaListener(topics="credits.v1",groupId="audit-v1")
    public void receive(String payload){store("audit",payload);}

    @GetMapping("/api/audit/{reference}")
    List<?> history(@PathVariable String reference){
        return db.sql("select payload::text from audit where reference=? order by id")
            .param(reference).query(String.class).list().stream().map(json::readTree).toList();
    }
}

@Profile("notification")
@RestController
class Notifications extends Inbox {
    Notifications(JdbcClient db){super(db);}
    @Transactional
    @KafkaListener(topics="credits.v1",groupId="notification-v1")
    public void receive(String payload){
        if("CreditRequestDecidedEvent".equals(json.readTree(payload).get("eventType").asString()))
            store("notification",payload);
    }

    @GetMapping("/api/client/notifications")
    List<?> list(@AuthenticationPrincipal Jwt jwt){
        return db.sql("""
            select id,reference,seen,payload->>'status' status,payload->>'reason' reason,
            payload->>'timestamp' created_at,case when payload->>'status'='ACCEPTED'
            then 'Crédit accepté' else 'Crédit refusé' end message
            from notification where customer_id=? order by id desc
            """).param(jwt.getSubject()).query().listOfRows();
    }
    @GetMapping("/api/client/notifications/count")
    long count(@AuthenticationPrincipal Jwt jwt){
        return db.sql("select count(*) from notification where customer_id=? and not seen")
            .param(jwt.getSubject()).query(Long.class).single();
    }
    @PutMapping("/api/client/notifications/{id}")
    void read(@AuthenticationPrincipal Jwt jwt,@PathVariable long id){
        db.sql("update notification set seen=true where customer_id=? and id=?")
            .params(jwt.getSubject(),id).update();
    }
}