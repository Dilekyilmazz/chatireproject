<template>
  <div class="container">
    <h1 class="text-center">Welcome to Chatire!</h1>
    <div id="auth-container" class="row">
      <div class="col-sm-4 offset-sm-4">

        <!-- Tabs (Vue control) -->
        <ul class="nav nav-tabs nav-justified" role="tablist">
          <li class="nav-item">
            <a class="nav-link" :class="{ active: activeTab === 'signup' }"
               href="#signup" role="tab" @click.prevent="activeTab = 'signup'">
              Sign Up
            </a>
          </li>
          <li class="nav-item">
            <a class="nav-link" :class="{ active: activeTab === 'signin' }"
               href="#signin" role="tab" @click.prevent="activeTab = 'signin'">
              Sign In
            </a>
          </li>
        </ul>

        <div class="tab-content pt-3">
          <!-- Sign Up -->
          <div class="tab-pane fade" :class="{ 'show active': activeTab === 'signup' }" id="signup">
            <form @submit.prevent="signUp">
              <div class="form-group">
                <input v-model.trim="email" type="email" class="form-control" placeholder="Email Address">
              </div>
              <div class="form-row">
                <div class="form-group col-md-6">
                  <input v-model.trim="username" type="text" class="form-control" placeholder="Username" required>
                </div>
                <div class="form-group col-md-6">
                  <input v-model="password" type="password" class="form-control" placeholder="Password" required>
                </div>
              </div>
              <div class="form-group form-check">
                <input class="form-check-input" type="checkbox" v-model="tocAccepted" required>
                <label class="form-check-label">Accept terms and Conditions</label>
              </div>
              <button :disabled="loading" type="submit" class="btn btn-block btn-primary">
                {{ loading ? 'Please wait…' : 'Sign up' }}
              </button>
            </form>
          </div>

          <!-- Sign In -->
          <div class="tab-pane fade" :class="{ 'show active': activeTab === 'signin' }" id="signin">
            <form @submit.prevent="signIn">
              <div class="form-group">
                <input v-model.trim="username" type="text" class="form-control" placeholder="Username" required>
              </div>
              <div class="form-group">
                <input v-model="password" type="password" class="form-control" placeholder="Password" required>
              </div>
              <button :disabled="loading" type="submit" class="btn btn-block btn-primary">
                {{ loading ? 'Signing in…' : 'Sign in' }}
              </button>
            </form>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script>
/**
 * Djoser endpoint’leri:
 * - Kayıt:  POST /auth/users/
 * - Login:  POST /auth/token/login/
 */
const API = 'http://127.0.0.1:8000'

function toFormUrlEncoded(obj) {
  return Object.keys(obj)
    .map(k => {
      const v = (obj[k] == null ? '' : obj[k])
      return encodeURIComponent(k) + '=' + encodeURIComponent(v)
    })
    .join('&')
}

export default {
  name: 'UserAuth',
  data () {
    return {
      activeTab: 'signup',
      email: '',
      username: '',
      password: '',
      tocAccepted: true,
      loading: false
    }
  },
  methods: {
    async signUp () {
      try {
        this.loading = true
        // Djoser: /auth/users/
        const res = await fetch(`${API}/auth/users/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: toFormUrlEncoded({
            email: this.email,
            username: this.username,
            password: this.password
          })
        })

        const data = await res.json()
        if (!res.ok) {
          // Hata mesajlarını tek string yapıp göster
          const msg = typeof data === 'object'
            ? Object.values(data).flat().join('\n')
            : 'Sign up failed'
          alert(msg)
          return
        }

        alert('Your account has been created. You will be signed in automatically.')
        // otomatik giriş
        await this.signIn()
      } catch (e) {
        alert('Sign up failed')
      } finally {
        this.loading = false
      }
    },

    async signIn () {
      try {
        this.loading = true
        // Djoser: /auth/token/login/
        const res = await fetch(`${API}/auth/token/login/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: toFormUrlEncoded({
            username: this.username,
            password: this.password
          })
        })
        const data = await res.json()
        if (!res.ok || !data.auth_token) {
          const msg = typeof data === 'object'
            ? Object.values(data).flat().join('\n') || 'Sign in failed'
            : 'Sign in failed'
          alert(msg)
          return
        }

        // oturumu sakla ve sohbet sayfasına git
        sessionStorage.setItem('authToken', data.auth_token)
        sessionStorage.setItem('username', this.username)
        this.$router.push('/chats')
      } catch (e) {
        alert('Sign in failed')
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
#auth-container { margin-top: 50px; }
.tab-content { padding-top: 20px; }
</style>
