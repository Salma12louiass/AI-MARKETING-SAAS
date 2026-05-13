import { defineStore } from 'pinia'

export const useBillingStore = defineStore('billing', {
  state: () => ({
    invoices: [],
    paymentMethod: null,
  }),
  actions: {
    setPaymentMethod(method) {
      this.paymentMethod = method
    },
    addInvoice(invoice) {
      this.invoices.push(invoice)
    },
  },
})
