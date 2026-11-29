import axiosClient from './apiClient';

export async function fetchMeetings() {
    try {
        const response = await axiosClient.get('/api/meetings')
        return response.data

    } catch (error) {
        console.error(error.response.data.message)
    }
}
export async function getMeetingTranscript(id) {
    try {
        const response = await axiosClient.get(`/api/transcript/${id}`)
        return response.data

    } catch (error) {
        console.error(error.response.data.message)
    }
}

export async function getMeetingSummary(id) {
    try {
        const response = await axiosClient.get(`/api/summary/${id}`)
        return response.data

    } catch (error) {
        console.error(error.response.data.message)
    }
}


