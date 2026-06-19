<template>
  <div id="app-container">
    <Navbar />
    <div class="main-content">
      <router-view />
    </div>
  </div>
</template>

<script>
import Navbar from './components/Navbar.vue';

export default {
  name: 'App',
  components: { Navbar },
};
</script>

<style>
#app-container {
  min-height: 100vh;
  background: #f0f2f5;
}
.main-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
  padding-top: 70px;
}
</style>
