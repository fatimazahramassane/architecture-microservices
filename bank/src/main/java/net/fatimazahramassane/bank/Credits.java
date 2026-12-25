package net.fatimazahramassane.bank;
import java.util.*;
import java.time.*;
import jakarta.validation.Valid;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import static org.springframework.http.HttpStatus.*;

@RestController
@Profile("credit")
@Transactional
class Credits {
    private final JdbcClient db;
    private final CreditService service;

    Credits(JdbcClient db, CreditService service) {
        this.db = db;
        this.service = service;
    }

    @PostMapping("/api/client/credits")
    CreditRequest create(@AuthenticationPrincipal Jwt jwt,@Valid @RequestBody Deposit data){
        return service.submit(jwt.getSubject(),data,CreditChannel.ANGULAR);
    }

    private List<CreditRequest> mine(String owner){
        return db.sql("select * from credit where customer_id=? order by created_at desc")
            .param(owner).query(CreditRequest.class).list();
    }
    @GetMapping("/api/client/credits")
    List<CreditRequest> list(@AuthenticationPrincipal Jwt jwt){return mine(jwt.getSubject());}

    @GetMapping("/api/client/credits/{id}")
    CreditRequest detail(@AuthenticationPrincipal Jwt jwt,@PathVariable UUID id){
        return db.sql("select * from credit where id=? and customer_id=?").params(id,jwt.getSubject())
            .query(CreditRequest.class).optional().orElseThrow(()->new ResponseStatusException(NOT_FOUND));
    }

    @GetMapping("/api/advisor/credits")
    List<CreditRequest> all(){
        return db.sql("select * from credit order by created_at desc").query(CreditRequest.class).list();
    }

    @PutMapping("/api/advisor/credits/{id}")
    CreditRequest decide(@AuthenticationPrincipal Jwt jwt,@PathVariable UUID id,@Valid @RequestBody Decision d){
        return service.decide(jwt.getSubject(), id, d);
    }

    @GetMapping("/api/advisor/stats")
    Map<String,Object> stats(@RequestParam(defaultValue="1900-01-01") LocalDate from,
                             @RequestParam(defaultValue="9999-12-30") LocalDate to){
        if(from.isAfter(to)) throw new ResponseStatusException(BAD_REQUEST);
        return db.sql("""
            select count(*) filter(where status='PENDING') pending,
                   count(*) filter(where status='ACCEPTED') accepted,
                   count(*) filter(where status='REFUSED') refused,
                   round(avg(extract(epoch from decided_at-created_at)),2) seconds
            from credit where created_at>=? and created_at<?
            """).params(from,to.plusDays(1)).query().singleRow();
    }

    @PostMapping("/api/client/link")
    Map<String,UUID> link(@AuthenticationPrincipal Jwt jwt){
        UUID code=UUID.randomUUID();
        if(db.sql("""
            insert into binding(customer_id,code,expires) values(?,?,now()+interval '5 minutes')
            on conflict(customer_id) do update set code=excluded.code,expires=excluded.expires
            where binding.telegram is null
            """).params(jwt.getSubject(),code).update()!=1) throw new ResponseStatusException(CONFLICT);
        return Map.of("code",code);
    }
    @DeleteMapping("/api/client/link")
    void unlink(@AuthenticationPrincipal Jwt jwt){
        db.sql("delete from binding where customer_id=?").param(jwt.getSubject()).update();
    }
    @GetMapping("/api/client/link")
    boolean linked(@AuthenticationPrincipal Jwt jwt){
        return db.sql("select exists(select from binding where customer_id=? and telegram is not null)")
            .param(jwt.getSubject()).query(Boolean.class).single();
    }
    @PostMapping("/internal/link")
    void consume(@Valid @RequestBody Link l){
        if(db.sql("""
            update binding set telegram=?,code=null,binding_id=?
            where code=? and expires>clock_timestamp() and telegram is null
            """).params(l.telegram(),UUID.randomUUID(),l.code()).update()!=1)
            throw new ResponseStatusException(GONE);
    }
    @GetMapping("/internal/binding")
    Map<String,UUID> binding(@RequestHeader("Telegram") String telegram){
        return Map.of("binding",db.sql("select binding_id from binding where telegram=?")
            .param(telegram).query(UUID.class).optional().orElseThrow(()->new ResponseStatusException(NOT_FOUND)));
    }
    private String owner(UUID binding){
        return db.sql("select customer_id from binding where binding_id=? for share")
            .param(binding).query(String.class).optional().orElseThrow(()->new ResponseStatusException(FORBIDDEN));
    }
    @GetMapping("/internal/credits")
    List<CreditRequest> status(@RequestHeader("Binding") UUID binding){return mine(owner(binding));}
    @PostMapping("/internal/credits")
    CreditRequest telegram(@RequestHeader("Binding") UUID binding,@Valid @RequestBody Deposit d){
        return service.submit(owner(binding),d,CreditChannel.TELEGRAM);
    }
}