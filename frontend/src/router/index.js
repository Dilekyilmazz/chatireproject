import Vue from 'vue'
import Router from 'vue-router'

import Chat from '@/components/Chat'
import UserAuth from '@/components/UserAuth'

Vue.use(Router)

const router = new Router({
  routes: [
    {
      path: '/chats/:uri?',
      name: 'chat',
      component: Chat
    },
    {
      path: '/auth',
      name: 'userAuth',
      component: UserAuth
    },
    {
      path: '/', redirect: '/auth'
    }
  ]
})

// Guard: eğer giriş yapılmamışsa /auth sayfasına yönlendir
router.beforeEach((to, from, next) => {
  if (sessionStorage.getItem('authToken') !== null || to.path === '/auth') {
    next()
  } else {
    next('/auth')
  }
})

export default router
