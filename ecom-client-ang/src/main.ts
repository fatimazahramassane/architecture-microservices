import { platformBrowserDynamic } from '@angular/platform-browser-dynamic';
import { bootstrapApplication } from '@angular/platform-browser';
import { AppModule } from './app/app.module';

if (location.pathname.startsWith('/bank')) {
  import('./app/bank').then(({Bank}) => bootstrapApplication(Bank));
} else {
  platformBrowserDynamic().bootstrapModule(AppModule, {ngZoneEventCoalescing:true})
    .catch(err => console.error(err));
}