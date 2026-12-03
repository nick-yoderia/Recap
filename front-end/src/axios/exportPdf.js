import axiosClient from './apiClient'

// Request the meeting's summary as a PDF and trigger a browser download.
export async function exportPdf(id, title) {
    try {
        const response = await axiosClient.get(`/api/pdf/${id}`, { responseType: 'blob' })

        const url = URL.createObjectURL(response.data)
        const link = document.createElement('a')
        link.href = url
        link.download = `${title || `meeting-${id}`}.pdf`
        document.body.appendChild(link)
        link.click()
        link.remove()
        URL.revokeObjectURL(url)

    } catch (error) {
        console.error("Error exporting PDF", error)
        throw error
    }
}
