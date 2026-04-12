import { createRouter, createWebHistory } from "vue-router";

import LoginView from "../views/LoginView.vue";
import RegisterView from "../views/RegisterView.vue";
import NoticeListView from "../views/NoticeListView.vue";
import NoticeCreateView from "../views/NoticeCreateView.vue";
import NoticeDetailView from "../views/NoticeDetailView.vue";
import MyNoticesView from "../views/MyNoticesView.vue";
import { useAuthStore } from "../stores/auth";

const routes = [
  { path: "/", redirect: "/notices" },
  { path: "/login", name: "login", component: LoginView },
  { path: "/register", name: "register", component: RegisterView },
  { path: "/notices", name: "notices", component: NoticeListView, meta: { requiresAuth: true } },
  { path: "/notices/create", name: "notice-create", component: NoticeCreateView, meta: { requiresAuth: true } },
  { path: "/notices/:id", name: "notice-detail", component: NoticeDetailView, meta: { requiresAuth: true } },
  { path: "/my-notices", name: "my-notices", component: MyNoticesView, meta: { requiresAuth: true } },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach(async (to) => {
  const auth = useAuthStore();
  await auth.initializeAuth();

  if (to.meta.requiresAuth && !auth.isAuthenticated.value) {
    return { path: "/login", query: { redirect: to.fullPath } };
  }
  if ((to.path === "/login" || to.path === "/register") && auth.isAuthenticated.value) {
    return { path: "/notices" };
  }
  return true;
});

export default router;
