<template>
  <div class="container">
    <div class="row">
      <div class="col-sm-6 offset-3">
        <!-- Aktif oturum -->
        <div v-if="sessionStarted" id="chat-container" class="card">
          <div class="card-header text-white text-center font-weight-bold subtle-blue-gradient">
            Share the page URL to invite new friends
          </div>

          <div class="card-body">
            <div class="container chat-body" ref="chatBody">
              <!-- Mesajlar -->
              <div v-for="(m, i) in messages" :key="i" class="row chat-section">
                <!-- Karşı taraf -->
                <template v-if="m.user && m.user.username !== username">
                  <div class="col-sm-2">
                    <img class="rounded-circle" :src="avatar(m.user.username, '333333')" />
                  </div>
                  <div class="col-sm-7">
                    <span class="card-text speech-bubble speech-bubble-peer">
                      {{ m.message }}
                    </span>
                  </div>
                </template>

                <!-- Ben -->
                <template v-else>
                  <div class="col-sm-7 offset-3">
                    <span class="card-text speech-bubble speech-bubble-user float-right text-white subtle-blue-gradient">
                      {{ m.message }}
                    </span>
                  </div>
                  <div class="col-sm-2">
                    <img class="rounded-circle" :src="avatar(username, '007bff')" />
                  </div>
                </template>
              </div>
            </div>
          </div>

          <!-- Mesaj gönder -->
          <div class="card-footer text-muted">
            <form @submit.prevent="sendMessage">
              <div class="row">
                <div class="col-sm-10">
                  <input
                    v-model="messageText"
                    type="text"
                    placeholder="Type a message"
                    @keyup.enter="sendMessage"
                  />
                </div>
                <div class="col-sm-2">
                  <button class="btn btn-primary" :disabled="sending || !messageText.trim()">Send</button>
                </div>
              </div>
            </form>
          </div>
        </div>

        <!-- Henüz oturum yok -->
        <div v-else>
          <h3 class="text-center">Welcome !</h3>
          <br />
          <p class="text-center">
            To start chatting with friends click on the button below, it'll start a new chat session
            and then you can invite your friends over to chat!
          </p>
          <br />
          <button @click="startChatSession" class="btn btn-primary btn-lg btn-block">
            Start Chatting
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data () {
    return {
      sessionStarted: false,
      messages: [],
      messageText: '',
      sending: false,
      username: '',
      poll: null
    }
  },

  created () {
    this.username = sessionStorage.getItem('username') || ''
    const uri = this.$route.params.uri
    if (uri) this.joinChatSession()

    // 3 sn'de bir geçmişi yenile (polling)
    this.poll = setInterval(() => {
      const u = this.$route.params.uri
      if (!u) return
      this.fetchChatSessionHistory()
    }, 3000)
  },

  beforeDestroy () {
    if (this.poll) clearInterval(this.poll)
  },

  watch: {
    // /chats/:uri değişirse tekrar katıl & geçmişi çek
    '$route.params.uri' () {
      const uri = this.$route.params.uri
      if (uri) this.joinChatSession()
    }
  },

  methods: {
    avatar (name, color) {
      const letter = (name || '?').charAt(0).toUpperCase()
      return `http://placehold.it/40/${color}/fff&text=${encodeURIComponent(letter)}`
    },

    scrollToBottom () {
      this.$nextTick(() => {
        const el = this.$refs.chatBody
        if (el) el.scrollTop = el.scrollHeight
      })
    },

    // --- JOIN: odaya katıl (PATCH) ve sonra geçmişi çek ---
    async joinChatSession () {
      const uri = this.$route.params.uri
      if (!uri) return
      const token = sessionStorage.getItem('authToken')

      try {
        const res = await fetch(`http://127.0.0.1:8000/api/chats/${uri}/`, {
          method: 'PATCH',
          headers: {
            Authorization: `Token ${token}`,
            'Content-Type': 'application/x-www-form-urlencoded'
          },
          body: new URLSearchParams({ username: this.username }).toString()
        })
        const data = await res.json()

        const isMember = (data.members || []).some(m => m.username === this.username)
        if (isMember) {
          this.sessionStarted = true
          await this.fetchChatSessionHistory()
        } else {
          alert('Bu sohbete katılamadın (geçersiz bağlantı veya yetki).')
        }
      } catch (e) {
        alert('Sohbete katılma sırasında hata oluştu')
      }
    },

    // --- Geçmişi çek (GET) ---
    async fetchChatSessionHistory () {
      const uri = this.$route.params.uri
      if (!uri) return
      const token = sessionStorage.getItem('authToken')

      try {
        const res = await fetch(`http://127.0.0.1:8000/api/chats/${uri}/messages/`, {
          headers: { Authorization: `Token ${token}` }
        })
        const data = await res.json()
        this.messages = (data && data.messages) ? data.messages : []
        this.sessionStarted = true
        this.scrollToBottom()
      } catch (e) {
        alert('Mesaj geçmişi alınamadı')
      }
    },

    // --- Yeni oda başlat ---
    startChatSession () {
      const token = sessionStorage.getItem('authToken')
      fetch('http://127.0.0.1:8000/api/chats/', {
        method: 'POST',
        headers: { Authorization: `Token ${token}` }
      })
        .then(r => r.json())
        .then(({ uri, status }) => {
          if (status !== 'SUCCESS') return alert('Could not start session')
          this.sessionStarted = true
          this.$router.push(`/chats/${uri}`)
        })
        .catch(() => {
          alert('Oturum başlatılamadı')
        })
    },

    // --- Mesaj gönder ---
    sendMessage () {
      const text = this.messageText.trim()
      if (!text) return
      const uri = this.$route.params.uri
      if (!uri) return

      const token = sessionStorage.getItem('authToken')
      this.sending = true

      fetch(`http://127.0.0.1:8000/api/chats/${uri}/messages/`, {
        method: 'POST',
        headers: {
          Authorization: `Token ${token}`,
          'Content-Type': 'application/x-www-form-urlencoded'
        },
        body: new URLSearchParams({ message: text }).toString()
      })
        .then(r => r.json())
        .then(({ user, message }) => {
          this.messages.push({ user, message })
          this.messageText = ''
          this.scrollToBottom()
        })
        .catch(() => {
          alert('Mesaj gönderilemedi')
        })
        .finally(() => {
          this.sending = false
        })
    }
  }
}
</script>

<style scoped>
h1, h2 { font-weight: normal; }
ul { list-style-type: none; padding: 0; }
li { display: inline-block; margin: 0 10px; }

.btn { border-radius: 0 !important; }

.card-footer input[type="text"] {
  background-color: #ffffff;
  color: #444444;
  padding: 7px;
  font-size: 13px;
  border: 2px solid #cccccc;
  width: 100%;
  height: 38px;
}

.card-header a { text-decoration: underline; }
.card-body { background-color: #ddd; }

.chat-body {
  margin-top: -15px;
  margin-bottom: -5px;
  height: 380px;
  overflow-y: auto;
}

.speech-bubble {
  display: inline-block;
  position: relative;
  border-radius: 0.4em;
  padding: 10px;
  background-color: #fff;
  font-size: 14px;
}

.subtle-blue-gradient { background: linear-gradient(45deg,#004bff, #007bff); }

.speech-bubble-user:after {
  content: "";
  position: absolute;
  right: 4px; top: 10px;
  width: 0; height: 0;
  border: 20px solid transparent;
  border-left-color: #007bff;
  border-right: 0; border-top: 0;
  margin-top: -10px; margin-right: -20px;
}

.speech-bubble-peer:after {
  content: "";
  position: absolute;
  left: 3px; top: 10px;
  width: 0; height: 0;
  border: 20px solid transparent;
  border-right-color: #ffffff;
  border-top: 0; border-left: 0;
  margin-top: -10px; margin-left: -20px;
}

.chat-section:first-child { margin-top: 10px; }
chat-section { margin-top: 15px; }
.send-section { margin-bottom: -20px; padding-bottom: 10px; }
</style>
