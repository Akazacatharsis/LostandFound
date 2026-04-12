<script setup>
import { reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";
import { getErrorMessage } from "../utils/getErrorMessage";

const router = useRouter();
const route = useRoute();
const auth = useAuthStore();

const loading = ref(false);
const error = ref("");
const form = reactive({
  login_id: "",
  password: "",
  remember: true,
});

async function submitLogin() {
  loading.value = true;
  error.value = "";
  try {
    await auth.login(form);
    const next = route.query.redirect || "/notices";
    router.push(next);
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to login.");
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <section class="panel narrow">
    <h2>Login</h2>
    <p class="muted">Use your login ID and password.</p>

    <form @submit.prevent="submitLogin" class="stack">
      <label>
        Login ID
        <input v-model.trim="form.login_id" required />
      </label>
      <label>
        Password
        <input v-model="form.password" type="password" required />
      </label>
      <label class="inline">
        <input v-model="form.remember" type="checkbox" />
        Remember me
      </label>

      <button type="submit" :disabled="loading">
        {{ loading ? "Logging in..." : "Login" }}
      </button>
    </form>

    <p v-if="error" class="error">{{ error }}</p>
    <p class="muted">
      No account?
      <RouterLink to="/register">Register here</RouterLink>
    </p>
  </section>
</template>
