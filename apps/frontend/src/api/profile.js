import request from './request'

export const profileApi = {
  getProfile: () => {
    return request.get('/v1/system/profile/')
  },
  updateProfile: (data) => {
    return request.put('/v1/system/profile/', data)
  },
  uploadAvatar: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/v1/system/avatar/upload/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },
  deleteAvatar: () => {
    return request.delete('/v1/system/avatar/upload/')
  }
}
