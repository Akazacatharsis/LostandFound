<script setup>
import { computed } from "vue";
import { RouterLink, RouterView, useRouter } from "vue-router";
import { useAuthStore } from "./stores/auth";

const router = useRouter();
const auth = useAuthStore();
const nickname = computed(() => auth.state.user?.nickname || auth.state.user?.login_id || "");
const initials = computed(() => (nickname.value ? nickname.value.trim().slice(0, 1).toUpperCase() : "U"));

async function handleLogout() {
  await auth.logout();
  router.push("/login");
}
</script>

<template>
  <div class="app-shell">
    <div class="bg-orb bg-orb-a"></div>
    <div class="bg-orb bg-orb-b"></div>
    <header class="topbar">
      <div class="brand">
        <p class="kicker">Community Retrieval Network</p>
        <h1>Lost &amp; Found Board</h1>
      </div>
      <nav v-if="auth.isAuthenticated.value" class="nav">
        <RouterLink to="/notices">All Notices</RouterLink>
        <RouterLink to="/notices/create">Create Notice</RouterLink>
        <RouterLink to="/my-notices">My Notices</RouterLink>
      </nav>
      <div v-if="auth.isAuthenticated.value" class="user-box">
        <div class="avatar">{{ initials }}</div>
        <span>{{ nickname }}</span>
        <button type="button" @click="handleLogout">Logout</button>
      </div>
    </header>

    <main class="content">
      <RouterView />
    </main>
  </div>
</template>
