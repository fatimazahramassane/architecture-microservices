import { Component, OnDestroy, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import Keycloak from 'keycloak-js';

@Component({
  selector:'app-root', standalone:true, imports:[CommonModule, FormsModule],
  templateUrl:'./bank.html', styleUrl:'./bank.css'
})
export class Bank implements OnInit, OnDestroy {
  auth = new Keycloak({url:'http://localhost:18080', realm:'E-Bank',clientId:'angular'});
  advisor=false; ready=false; busy=false; error=''; notice='';
  rows:any[]=[]; alerts:any[]=[]; history:any[]=[]; stats:any={};
  selected:any; linked=false; url=''; timer?:number;
  page='Accueil'; from=''; to=''; query=''; status=''; channel='';
  amount?:number; duration?:number; draft:any; reason='';
  labels:Record<string,string>={PENDING:'En attente',ACCEPTED:'Acceptée',REFUSED:'Refusée'};
  get unread(){return this.alerts.filter(x=>!x.seen).length;}
  get filtered(){return this.rows.filter(x=>
    x.reference.includes(this.query.trim().toUpperCase()) && (!this.status||x.status===this.status)
    && (!this.channel||x.channel===this.channel) && (!this.from||x.createdAt.slice(0,10)>=this.from)
    && (!this.to||x.createdAt.slice(0,10)<=this.to));}

  async ngOnInit(){
    try {
      if(await this.auth.init({pkceMethod:'S256',checkLoginIframe:false})){
        this.advisor=this.auth.hasRealmRole('ADVISOR');
        await this.refresh();
      }
    } catch {this.error='Connexion indisponible. Rechargez la page.';}
    this.ready=true;
  }
  ngOnDestroy(){window.clearInterval(this.timer);}
  async api(path:string,method='GET',body?:unknown){
    await this.auth.updateToken(30);
    const response=await fetch('/api/'+path,{method,headers:{
      Authorization:'Bearer '+this.auth.token,'Content-Type':'application/json'
    },body:JSON.stringify(body)});
    if(!response.ok) throw new Error(String(response.status));
    const data=await response.text();
    return data?JSON.parse(data):null;
  }
  async run(action:()=>Promise<void>){
    if(this.busy)return;
    this.busy=true;this.error='';this.notice='';
    try{await action();}
    catch(e:any){this.error=e.message==='409'?'Conflit. Actualisez les données.':
      'Opération impossible. Vérifiez vos données ou reconnectez-vous.';}
    finally{this.busy=false;}
  }
  async load(){
    this.rows=await this.api((this.advisor?'advisor':'client')+'/credits');
    if(this.advisor){
      this.stats=await this.api('advisor/stats?from='+this.from+'&to='+this.to);
      if(this.selected)this.history=await this.api('audit/'+this.selected.reference);
    } else {
      this.alerts=await this.api('client/notifications');
      this.linked=await this.api('client/link');
    }
    if(this.selected)this.selected=this.rows.find(r=>r.id===this.selected.id);
  }
  refresh(){return this.run(()=>this.load());}
  go(page:string){
    this.page=page;this.selected=null;this.history=[];this.reason='';this.draft=null;
    this.refresh();
  }
  show(row:any){
    this.selected=row;this.reason='';this.history=[];
    if(this.advisor)this.refresh();
  }
  review(){
    this.draft={amount:this.amount,durationMonths:this.duration,confirmed:true,requestId:crypto.randomUUID()};
  }
  submit(){
    this.run(async()=>{
      const row=await this.api('client/credits','POST',this.draft);
      this.notice='Demande enregistrée sous la référence '+row.reference;
      this.page='Accueil';this.draft=null;this.amount=this.duration=undefined;
      await this.load();
    });
  }
  decide(status:string){
    if(!this.reason.trim()||!confirm('Confirmer cette décision définitive ?'))return;
    this.run(async()=>{
      this.selected=await this.api('advisor/credits/'+this.selected.id,'PUT',{status,reason:this.reason});
      this.notice='Décision enregistrée.';await this.load();
    });
  }
  read(id:number){this.run(async()=>{await this.api('client/notifications/'+id,'PUT');await this.load();});}
  link(){
    this.run(async()=>{
      window.clearInterval(this.timer);
      if(this.linked){
        await this.api('client/link','DELETE');this.url='';this.linked=false;return;
      }
      this.url='https://t.me/FatimazahraEBankBot?start='+(await this.api('client/link','POST')).code;
      const end=Date.now()+300000;
      this.timer=window.setInterval(async()=>{
        try{this.linked=await this.api('client/link');}
        catch{this.error='Vérification indisponible.';}
        if(this.linked||Date.now()>end){window.clearInterval(this.timer);this.url='';}
      },3000);
    });
  }
}