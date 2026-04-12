<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";
import { getErrorMessage } from "../utils/getErrorMessage";

const router = useRouter();
const auth = useAuthStore();

const loading = ref(false);
const error = ref("");
const form = reactive({
  login_id: "",
  nickname: "",
  email: "",
  password: "",
  confirmPassword: "",
  profile_image: null,
});

function onProfileImageChange(event) {
  const [file] = event.target.files || [];
  form.profile_image = file || null;
}

async function submitRegister() {
  error.value = "";
  if (form.password !== form.confirmPassword) {
    error.value = "Passwords do not match.";
    return;
  }

  loading.value = true;
  try {
    const payload = new FormData();
    payload.append("login_id", form.login_id);
    payload.append("nickname", form.nickname);
    payload.append("email", form.email);
    payload.append("password", form.password);
    if (form.profile_image) {
      payload.append("profile_image", form.profile_image);
    }
    await auth.register(payload);
    router.push("/notices");
  } catch (err) {
    error.value = getErrorMessage(err, "Failed to register.");
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <section class="panel narrow">
    <h2>Register</h2>
    <p class="muted">Create your account to post and respond to notices.</p>

    <form @submit.prevent="submitRegister" class="stack">
      <label>
        Login ID
        <input v-model.trim="form.login_id" required />
      </label>
      <label>
        Nickname
        <input v-model.trim="form.nickname" required />
      </label>
      <label>
        Email
        <input v-model.trim="form.email" type="email" required />
      </label>
      <label>
        Password
        <input v-model="form.password" type="password" required />
      </label>
      <label>
        Confirm Password
        <input v-model="form.confirmPassword" type="password" required />
      </label>
      <label>
        Profile Image
        <input type="file" accept="image/*" @change="onProfileImageChange" />
      </label>

      <button type="submit" :disabled="loading">
        {{ loading ? "Registering..." : "Register" }}
      </button>
    </form>

    <p v-if="error" class="error">{{ error }}</p>
    <p class="muted">
      Already have an account?
      <RouterLink to="/login">Login here</RouterLink>
    </p>
  </section>
</template>
