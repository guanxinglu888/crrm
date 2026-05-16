import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'
import AutoImport from 'unplugin-auto-import/vite'
import Components from 'unplugin-vue-components/vite'
import { ElementPlusResolver } from 'unplugin-vue-components/resolvers'

export default defineConfig({
  plugins: [
    vue(),
    AutoImport({
      imports: ['vue', 'vue-router', 'pinia'],
      dts: 'src/auto-imports.d.ts',
      resolvers: [
        ElementPlusResolver()
      ],
      include: [/\.vue$/, /\.vue\?vue/],
      exclude: ['node_modules']
    }),
    Components({
      resolvers: [
        ElementPlusResolver()
      ],
      include: [/\.vue$/, /\.vue\?vue/],
      exclude: ['node_modules'],
      dts: 'src/components.d.ts'
    })
  ],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 8081,
    proxy: {
      '/api': {
        target: 'http://localhost:8089',
        changeOrigin: true
      },
      '/ws': {
        target: 'ws://localhost:8089',
        ws: true,
        changeOrigin: true,
        rewrite: (path) => path
      }
    }
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          'vue-vendor': ['vue', 'vue-router', 'pinia'],
          'echarts': ['echarts', 'zrender'],
          'leaflet': ['leaflet'],
          'export-excel': ['xlsx']
        },
        chunkFileNames: 'assets/js/[name]-[hash].js',
        entryFileNames: 'assets/js/[name]-[hash].js',
        assetFileNames: 'assets/[ext]/[name]-[hash].[ext]'
      }
    },
    chunkSizeWarningLimit: 300,
    sourcemap: false,
    minify: 'esbuild'
  },
  optimizeDeps: {
    include: ['vue', 'vue-router', 'pinia', 'echarts']
  }
})
