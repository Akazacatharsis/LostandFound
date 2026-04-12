import { createApp } from "vue";

import App from "./App.vue";
import router from "./router";
import { useAuthStore } from "./stores/auth";
import "./style.css";

async function bootstrap() {
  const auth = useAuthStore();
  await auth.initializeAuth();

  const app = createApp(App);
  app.use(router);
  app.mount("#app");
}

bootstrap();
