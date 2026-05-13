<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center flex-wrap gap-4">
      <div>
        <h1 class="text-3xl font-bold">👥 Gestion des leads</h1>
        <p class="text-gray-600 mt-1">Suivez vos prospects et clients</p>
      </div>
      <button @click="openAddModal" class="px-6 py-2 gradient-bg text-white rounded-lg hover:shadow-lg">
        + Nouveau lead
      </button>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
      <div class="bg-white dark:bg-dark-200 rounded-xl p-4">
        <p class="text-sm text-gray-500">Total leads</p>
        <p class="text-2xl font-bold">{{ stats.total }}</p>
        <p :class="stats.trend >= 0 ? 'text-green-500' : 'text-red-500'" class="text-xs">
          {{ stats.trend >= 0 ? '+' : '' }}{{ stats.trend }}%
        </p>
      </div>
      <div class="bg-white dark:bg-dark-200 rounded-xl p-4">
        <p class="text-sm text-gray-500">Conversions</p>
        <p class="text-2xl font-bold">{{ stats.converted }}</p>
      </div>
      <div class="bg-white dark:bg-dark-200 rounded-xl p-4">
        <p class="text-sm text-gray-500">Taux conversion</p>
        <p class="text-2xl font-bold">{{ stats.conversion_rate }}%</p>
      </div>
      <div class="bg-white dark:bg-dark-200 rounded-xl p-4">
        <p class="text-sm text-gray-500">Valeur totale</p>
        <p class="text-2xl font-bold">{{ formatPrice(stats.total_value) }}</p>
      </div>
    </div>

    <!-- Filtres -->
    <div class="bg-white dark:bg-dark-200 rounded-xl p-4 flex flex-wrap gap-3">
      <button
        v-for="status in statuses"
        :key="status"
        @click="filterStatus = status"
        :class="filterStatus === status ? 'gradient-bg text-white' : 'bg-gray-100'"
        class="px-4 py-2 rounded-lg text-sm transition"
      >
        {{ status }}
      </button>
      <input
        v-model="searchQuery"
        type="text"
        placeholder="🔍 Rechercher..."
        class="flex-1 px-4 py-2 border rounded-lg"
      >
    </div>

    <!-- Table -->
    <div class="bg-white dark:bg-dark-200 rounded-2xl shadow-sm overflow-hidden">
      <div v-if="loading" class="flex justify-center py-12">
        <div class="w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full animate-spin"></div>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-gray-50 dark:bg-dark-100">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium uppercase">Client</th>
              <th class="px-6 py-3 text-left text-xs font-medium uppercase">Contact</th>
              <th class="px-6 py-3 text-left text-xs font-medium uppercase">Statut</th>
              <th class="px-6 py-3 text-left text-xs font-medium uppercase">Valeur</th>
              <th class="px-6 py-3 text-left text-xs font-medium uppercase">Actions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200">
            <tr v-for="lead in filteredLeads" :key="lead.id" class="hover:bg-gray-50 transition">
              <td class="px-6 py-4">
                <div class="flex items-center space-x-3">
                  <div class="w-10 h-10 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-full flex items-center justify-center text-white font-bold">
                    {{ lead.name?.charAt(0) }}
                  </div>
                  <div>
                    <p class="font-medium">{{ lead.name }}</p>
                    <p class="text-xs text-gray-500">{{ lead.company }}</p>
                  </div>
                </div>
              </td>
              <td class="px-6 py-4">
                <p class="text-sm">{{ lead.email }}</p>
                <p class="text-xs text-gray-500">{{ lead.phone }}</p>
              </td>
              <td class="px-6 py-4">
                <span class="px-2 py-1 text-xs rounded-full" :class="getStatusBadge(lead.status)">
                  {{ lead.status }}
                </span>
              </td>
              <td class="px-6 py-4 font-semibold text-green-600">{{ formatPrice(lead.value) }}</td>
              <td class="px-6 py-4">
                <div class="flex space-x-2">
                  <button @click="editLead(lead)" class="text-blue-600 hover:text-blue-800">✏️</button>
                  <button @click="confirmDelete(lead)" class="text-red-600 hover:text-red-800">🗑️</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal Ajout/Modification -->
    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-2xl p-6 max-w-md w-full mx-4">
        <div class="flex justify-between items-center mb-4">
          <h2 class="text-xl font-bold">{{ editingLead ? 'Modifier le lead' : 'Nouveau lead' }}</h2>
          <button @click="closeModal" class="text-gray-500 hover:text-gray-700 text-2xl">✕</button>
        </div>

        <form @submit.prevent="saveLead" class="space-y-4">
          <input
            v-model="form.name"
            type="text"
            placeholder="Nom complet *"
            class="w-full px-4 py-2 border rounded-lg"
            required
          >
          <input
            v-model="form.email"
            type="email"
            placeholder="Email *"
            class="w-full px-4 py-2 border rounded-lg"
            required
          >
          <input
            v-model="form.phone"
            type="tel"
            placeholder="Téléphone"
            class="w-full px-4 py-2 border rounded-lg"
          >
          <input
            v-model="form.company"
            type="text"
            placeholder="Entreprise"
            class="w-full px-4 py-2 border rounded-lg"
          >
          <select v-model="form.status" class="w-full px-4 py-2 border rounded-lg">
            <option v-for="s in statuses.filter(s => s !== 'Tous')" :key="s" :value="s">{{ s }}</option>
          </select>
          <input
            v-model="form.value"
            type="number"
            placeholder="Valeur (€)"
            class="w-full px-4 py-2 border rounded-lg"
          >

          <div class="flex space-x-3 pt-2">
            <button type="submit" :disabled="saving" class="flex-1 py-2 gradient-bg text-white rounded-lg disabled:opacity-50">
              {{ saving ? 'Sauvegarde...' : (editingLead ? 'Modifier' : 'Ajouter') }}
            </button>
            <button type="button" @click="closeModal" class="flex-1 py-2 border rounded-lg">Annuler</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal confirmation suppression -->
    <div v-if="showDeleteModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-2xl p-6 max-w-md w-full mx-4">
        <h2 class="text-xl font-bold mb-4">Confirmer la suppression</h2>
        <p>Voulez-vous vraiment supprimer le lead "{{ leadToDelete?.name }}" ?</p>
        <div class="flex space-x-3 mt-6">
          <button @click="deleteLead" class="flex-1 py-2 bg-red-600 text-white rounded-lg">Supprimer</button>
          <button @click="showDeleteModal = false" class="flex-1 py-2 border rounded-lg">Annuler</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import crmService from '../services/crmService'

const loading = ref(false)
const saving = ref(false)
const showModal = ref(false)
const showDeleteModal = ref(false)
const editingLead = ref(null)
const leadToDelete = ref(null)
const filterStatus = ref('Tous')
const searchQuery = ref('')
const leads = ref([])
const stats = ref({
  total: 0,
  converted: 0,
  conversion_rate: 0,
  total_value: 0,
  trend: 0
})

const statuses = ['Tous', 'Nouveau', 'Contacté', 'Négociation', 'Gagné', 'Perdu']

const form = ref({
  name: '',
  email: '',
  phone: '',
  company: '',
  status: 'Nouveau',
  value: 0
})

const filteredLeads = computed(() => {
  let filtered = leads.value
  if (filterStatus.value !== 'Tous') {
    filtered = filtered.filter(l => l.status === filterStatus.value)
  }
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(l =>
      l.name?.toLowerCase().includes(query) ||
      l.email?.toLowerCase().includes(query) ||
      l.company?.toLowerCase().includes(query)
    )
  }
  return filtered
})

const getStatusBadge = (status) => {
  const badges = {
    'Nouveau': 'bg-blue-100 text-blue-800',
    'Contacté': 'bg-yellow-100 text-yellow-800',
    'Négociation': 'bg-purple-100 text-purple-800',
    'Gagné': 'bg-green-100 text-green-800',
    'Perdu': 'bg-red-100 text-red-800'
  }
  return badges[status] || 'bg-gray-100'
}

const formatPrice = (price) => {
  if (!price) return '0 €'
  return new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' }).format(price)
}

const loadLeads = async () => {
  loading.value = true
  try {
    const result = await crmService.getLeads()
    leads.value = result.data || []
    stats.value = result.stats || stats.value
  } catch (error) {
    console.error('Erreur chargement leads:', error)
  } finally {
    loading.value = false
  }
}

const openAddModal = () => {
  editingLead.value = null
  form.value = {
    name: '',
    email: '',
    phone: '',
    company: '',
    status: 'Nouveau',
    value: 0
  }
  showModal.value = true
}

const editLead = (lead) => {
  editingLead.value = lead
  form.value = {
    name: lead.name,
    email: lead.email,
    phone: lead.phone || '',
    company: lead.company || '',
    status: lead.status,
    value: lead.value
  }
  showModal.value = true
}

const saveLead = async () => {
  saving.value = true
  try {
    if (editingLead.value) {
      await crmService.updateLead(editingLead.value.id, form.value)
    } else {
      await crmService.createLead(form.value)
    }
    await loadLeads()
    closeModal()
  } catch (error) {
    console.error('Erreur sauvegarde:', error)
    alert(error.response?.data?.message || 'Erreur lors de la sauvegarde')
  } finally {
    saving.value = false
  }
}

const confirmDelete = (lead) => {
  leadToDelete.value = lead
  showDeleteModal.value = true
}

const deleteLead = async () => {
  if (!leadToDelete.value) return

  try {
    await crmService.deleteLead(leadToDelete.value.id)
    await loadLeads()
    showDeleteModal.value = false
    leadToDelete.value = null
  } catch (error) {
    console.error('Erreur suppression:', error)
    alert('Erreur lors de la suppression')
  }
}

const closeModal = () => {
  showModal.value = false
  editingLead.value = null
}

onMounted(() => {
  loadLeads()
})
</script>
