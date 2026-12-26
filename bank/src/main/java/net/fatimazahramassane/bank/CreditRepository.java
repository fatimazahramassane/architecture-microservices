package net.fatimazahramassane.bank;

import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.web.server.ResponseStatusException;
import static org.springframework.http.HttpStatus.*;

@Profile("credit")
@org.springframework.stereotype.Repository
class CreditRepository {
    private final org.springframework.jdbc.core.simple.JdbcClient db;

    CreditRepository(org.springframework.jdbc.core.simple.JdbcClient db) {
        this.db = db;
    }

    CreditRequest save(String owner,Deposit d,CreditChannel channel){
        UUID id=UUID.randomUUID();
        int count=db.sql("""
            insert into credit(id,reference,customer_id,amount,duration_months,channel,request_id)
            values(?,?,?,?,?,?,?) on conflict(customer_id,request_id) do nothing
            """).params(id,"EB-"+id,owner,d.amount(),d.durationMonths(),channel.name(),d.requestId()).update();
        var row=db.sql("select * from credit where customer_id=? and request_id=?")
            .params(owner,d.requestId()).query(CreditRequest.class).single();
        if(row.amount().compareTo(d.amount())!=0 || row.durationMonths()!=d.durationMonths() || row.channel()!=channel)
            throw new ResponseStatusException(CONFLICT);
        if(count==1) event(row,"CreditRequestCreatedEvent");
        return row;
    }

    private void event(CreditRequest c,String type){
        db.sql("""
            insert into outbox(reference,payload)
            select reference,json_build_object('eventId',?::uuid,'eventType',?::text,'eventVersion',1,
             'reference',reference,'customerId',customer_id,'channel',channel,'status',status,
             'timestamp',coalesce(decided_at,created_at),'actor',coalesce(decided_by,customer_id),
             'reason',reason,'amount',amount,'durationMonths',duration_months)::text from credit where id=?
            """).params(UUID.randomUUID(),type,c.id()).update();
    }

    CreditRequest decide(String advisor, UUID id, Decision d) {
        var row=db.sql("""
            update credit set status=?,reason=?,decided_by=?,decided_at=clock_timestamp()
            where id=? and status='PENDING' returning *
            """).params(d.status().name(),d.reason().strip(),advisor,id)
            .query(CreditRequest.class).optional().orElseThrow(()->new ResponseStatusException(CONFLICT));
        event(row,"CreditRequestDecidedEvent");
        return row;
    }

}
