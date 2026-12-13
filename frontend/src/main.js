import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import './style.css';

const savedTheme = localStorage.getItem('elpizarron_theme') === 'light' ? 'light' : 'dark';
document.documentElement.setAttribute('data-theme', savedTheme);

createApp(App).use(router).mount('#app');
