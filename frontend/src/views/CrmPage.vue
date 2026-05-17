<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex justify-between items-center flex-wrap gap-4">
      <div>
        <h1 class="text-3xl font-bold text-white">👥 Gestion des leads</h1>
        <p class="text-gray-400 mt-1">Suivez vos prospects et clients</p>
      </div>
      <button @click="openAddModal" class="btn-primary">
        + Nouveau lead
      </button>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
      <div class="card stat-card p-4">
        <div class="stat-icon bg-blue-500/10">
          <span class="text-xl">👥</span>
        </div>
        <div>
          <p class="text-sm text-gray-400">Total leads</p>
          <p class="text-2xl font-bold text-white">{{ stats.total }}</p>
          <p :class="stats.trend >= 0 ? 'text-green-400' : 'text-red-400'" class="text-xs">
            {{ stats.trend >= 0 ? '+' : '' }}{{ stats.trend }}%
          </p>
        </div>
      </div>
      <div class="card stat-card p-4">
        <div class="stat-icon bg-green-500/10">
          <span class="text-xl">✅</span>
        </div>
        <div>
          <p class="text-sm text-gray-400">Conversions</p>
          <p class="text-2xl font-bold text-white">{{ stats.converted }}</p>
        </div>
      </div>
      <div class="card stat-card p-4">
        <div class="stat-icon bg-purple-500/10">
          <span class="text-xl">📊</span>
        </div>
        <div>
          <p class="text-sm text-gray-400">Taux conversion</p>
          <p class="text-2xl font-bold text-white">{{ stats.conversion_rate }}%</p>
        </div>
      </div>
      <div class="card stat-card p-4">
        <div class="stat-icon bg-emerald-500/10">
          <span class="text-xl">💰</span>
        </div>
        <div>
          <p class="text-sm text-gray-400">Valeur totale</p>
          <p class="text-2xl font-bold text-white">{{ formatPrice(stats.total_value) }}</p>
        </div>
      </div>
    </div>

    <!-- Filtres -->
    <div class="card p-4">
      <div class="flex flex-wrap gap-3 items-center">
        <div class="flex flex-wrap gap-2">
          <button
            v-for="status in statuses"
            :key="status"
            @click="filterStatus = status"
            :class="filterStatus === status ? 'filter-btn-active' : 'filter-btn-inactive'"
            class="px-4 py-2 rounded-xl text-sm font-medium transition-all duration-200"
          >
            {{ status }}
          </button>
        </div>
        <div class="flex-1 min-w-[200px]">
          <div class="relative">
            <span class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500">🔍</span>
            <input
              v-model="searchQuery"
              type="text"
              placeholder="Rechercher par nom, email ou entreprise..."
              class="input pl-10"
            >
          </div>
        </div>
      </div>
    </div>

    <!-- Table -->
    <div class="card overflow-hidden">
      <div v-if="loading" class="flex justify-center py-12">
        <div class="spinner !w-10 !h-10 border-4 border-primary-500 border-t-transparent"></div>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-white/5 border-b border-white/10">
            <tr>
              <th class="px-6 py-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Client</th>
              <th class="px-6 py-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Contact</th>
              <th class="px-6 py-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Statut</th>
              <th class="px-6 py-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Valeur</th>
              <th class="px-6 py-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-white/5">
            <tr v-for="lead in filteredLeads" :key="lead.id" class="table-row transition-all duration-200">
              <td class="px-6 py-4">
                <div class="flex items-center gap-3">
                  <div class="lead-avatar">
                    {{ lead.name?.charAt(0) || '?' }}
                  </div>
                  <div>
                    <p class="font-medium text-white">{{ lead.name }}</p>
                    <p class="text-xs text-gray-500">{{ lead.company || 'Entreprise non renseignée' }}</p>
                  </div>
                </div>
              </td>
              <td class="px-6 py-4">
                <p class="text-sm text-gray-300">{{ lead.email }}</p>
                <p class="text-xs text-gray-500">{{ lead.phone || 'Tél. non renseigné' }}</p>
              </td>
              <td class="px-6 py-4">
                <span class="status-badge" :class="getStatusClass(lead.status)">
                  {{ lead.status }}
                </span>
              </td>
              <td class="px-6 py-4">
                <span class="font-semibold text-emerald-400">{{ formatPrice(lead.value) }}</span>
              </td>
              <td class="px-6 py-4">
                <div class="flex gap-2">
                  <button @click="editLead(lead)" class="action-btn" title="Modifier">
                    ✏️
                  </button>
                  <button @click="confirmDelete(lead)" class="action-btn delete-btn" title="Supprimer">
                    🗑️
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="filteredLeads.length === 0">
              <td colspan="5" class="px-6 py-12 text-center">
                <div class="text-5xl mb-3">📭</div>
                <p class="text-gray-400">Aucun lead trouvé</p>
                <p class="text-xs text-gray-500 mt-1">Modifiez les filtres ou ajoutez un nouveau lead</p>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal Ajout/Modification -->
    <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-container max-w-md">
        <div class="flex justify-between items-center mb-4 pb-4 border-b border-white/10">
          <h2 class="text-xl font-bold text-white">{{ editingLead ? 'Modifier le lead' : 'Nouveau lead' }}</h2>
          <button @click="closeModal" class="modal-close">✕</button>
        </div>

        <form @submit.prevent="saveLead" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-1">Nom complet *</label>
            <input
              v-model="form.name"
              type="text"
              placeholder="Jean Dupont"
              class="input"
              required
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-1">Email *</label>
            <input
              v-model="form.email"
              type="email"
              placeholder="jean@exemple.com"
              class="input"
              required
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-1">Téléphone</label>
            <input
              v-model="form.phone"
              type="tel"
              placeholder="+33 6 12 34 56 78"
              class="input"
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-1">Entreprise</label>
            <input
              v-model="form.company"
              type="text"
              placeholder="Nom de l'entreprise"
              class="input"
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-1">Statut</label>
            <select v-model="form.status" class="input">
              <option v-for="s in statuses.filter(s => s !== 'Tous')" :key="s" :value="s">{{ s }}</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-1">Valeur (€)</label>
            <input
              v-model="form.value"
              type="number"
              placeholder="0"
              class="input"
            >
          </div>

          <div class="flex gap-3 pt-4">
            <button type="submit" :disabled="saving" class="btn-primary flex-1">
              {{ saving ? 'Sauvegarde...' : (editingLead ? 'Modifier' : 'Ajouter') }}
            </button>
            <button type="button" @click="closeModal" class="btn-secondary flex-1">
              Annuler
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal confirmation suppression -->
    <div v-if="showDeleteModal" class="modal-overlay" @click.self="showDeleteModal = false">
      <div class="modal-container max-w-md">
        <div class="text-center">
          <div class="w-16 h-16 mx-auto mb-4 bg-red-500/20 rounded-full flex items-center justify-center">
            <span class="text-3xl">⚠️</span>
          </div>
          <h2 class="text-xl font-bold text-white mb-2">Confirmer la suppression</h2>
          <p class="text-gray-400">
            Voulez-vous vraiment supprimer le lead <span class="font-semibold text-white">"{{ leadToDelete?.name }}"</span> ?
          </p>
          <p class="text-xs text-gray-500 mt-1">Cette action est irréversible.</p>
          <div class="flex gap-3 mt-6">
            <button @click="deleteLead" class="btn-danger flex-1">Supprimer</button>
            <button @click="showDeleteModal = false" class="btn-secondary flex-1">Annuler</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useNotificationStore } from '../stores/notification'
import crmService from '../services/crmService'

const notificationStore = useNotificationStore()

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

const getStatusClass = (status) => {
  const classes = {
    'Nouveau': 'status-new',
    'Contacté': 'status-contacted',
    'Négociation': 'status-negotiation',
    'Gagné': 'status-won',
    'Perdu': 'status-lost'
  }
  return classes[status] || 'status-default'
}

const formatPrice = (price) => {
  if (!price && price !== 0) return '0 €'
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
    notificationStore.notifyError('Erreur lors du chargement des leads')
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
    value: lead.value || 0
  }
  showModal.value = true
}

const saveLead = async () => {
  if (!form.value.name || !form.value.email) {
    notificationStore.notifyWarning('Veuillez remplir les champs obligatoires')
    return
  }

  saving.value = true
  try {
    if (editingLead.value) {
      await crmService.updateLead(editingLead.value.id, form.value)
      notificationStore.notifySuccess('Lead modifié avec succès')
    } else {
      await crmService.createLead(form.value)
      notificationStore.notifySuccess('Lead créé avec succès')
    }
    await loadLeads()
    closeModal()
  } catch (error) {
    console.error('Erreur sauvegarde:', error)
    notificationStore.notifyError(error.response?.data?.message || 'Erreur lors de la sauvegarde')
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
    notificationStore.notifySuccess('Lead supprimé avec succès')
  } catch (error) {
    console.error('Erreur suppression:', error)
    notificationStore.notifyError('Erreur lors de la suppression')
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

<style scoped>
/* Card styling */
.card {
  background: rgba(20, 20, 30, 0.8);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 1rem;
  transition: all 0.3s ease;
}

/* Stat Card */
.stat-card {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Filter Buttons */
.filter-btn-active {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white;
  box-shadow: 0 5px 15px -5px rgba(59, 130, 246, 0.4);
}

.filter-btn-inactive {
  background: rgba(255, 255, 255, 0.05);
  color: #a1a1aa;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.filter-btn-inactive:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

/* Table Row */
.table-row {
  transition: all 0.3s ease;
}

.table-row:hover {
  background: rgba(255, 255, 255, 0.03);
}

/* Lead Avatar */
.lead-avatar {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 700;
  font-size: 16px;
}

/* Status Badges */
.status-badge {
  display: inline-flex;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.status-new {
  background: rgba(59, 130, 246, 0.15);
  color: #60a5fa;
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.status-contacted {
  background: rgba(245, 158, 11, 0.15);
  color: #fbbf24;
  border: 1px solid rgba(245, 158, 11, 0.3);
}

.status-negotiation {
  background: rgba(139, 92, 246, 0.15);
  color: #a78bfa;
  border: 1px solid rgba(139, 92, 246, 0.3);
}

.status-won {
  background: rgba(34, 197, 94, 0.15);
  color: #4ade80;
  border: 1px solid rgba(34, 197, 94, 0.3);
}

.status-lost {
  background: rgba(239, 68, 68, 0.15);
  color: #f87171;
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.status-default {
  background: rgba(255, 255, 255, 0.1);
  color: #9ca3af;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

/* Action Buttons */
.action-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn:hover {
  background: rgba(59, 130, 246, 0.2);
  border-color: rgba(59, 130, 246, 0.3);
}

.delete-btn:hover {
  background: rgba(239, 68, 68, 0.2);
  border-color: rgba(239, 68, 68, 0.3);
}

/* Input styling */
.input {
  width: 100%;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  color: white;
  transition: all 0.3s ease;
}

.input:focus {
  outline: none;
  border-color: #3b82f6;
  background: rgba(255, 255, 255, 0.08);
}

.input::placeholder {
  color: #52525b;
}

/* Select styling */
select.input {
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 20 20'%3E%3Cpath stroke='%23a1a1aa' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.5' d='M6 8l4 4 4-4'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 12px center;
  background-size: 20px;
}

/* Button styles */
.btn-primary {
  padding: 10px 24px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  border: none;
  border-radius: 10px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px -5px rgba(59, 130, 246, 0.4);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary {
  padding: 10px 24px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
}

.btn-danger {
  padding: 10px 24px;
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 10px;
  color: #ef4444;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-danger:hover {
  background: rgba(239, 68, 68, 0.3);
  border-color: rgba(239, 68, 68, 0.5);
}

/* Modal Overlay */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.8);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-container {
  background: #1a1a2e;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  padding: 1.5rem;
  width: 90%;
  max-height: 85vh;
  overflow-y: auto;
}

.modal-close {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #a1a1aa;
  transition: all 0.3s ease;
  cursor: pointer;
}

.modal-close:hover {
  background: rgba(239, 68, 68, 0.2);
  color: #ef4444;
  border-color: rgba(239, 68, 68, 0.3);
}

/* Spinner */
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.spinner {
  display: inline-block;
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* Responsive */
@media (max-width: 640px) {
  .stat-card {
    flex-direction: column;
    text-align: center;
  }

  .btn-primary, .btn-secondary {
    padding: 8px 16px;
    font-size: 14px;
  }

  .modal-container {
    padding: 1rem;
  }
}
</style>
