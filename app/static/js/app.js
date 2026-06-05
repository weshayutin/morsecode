function selectAvatar(el, avatarId) {
    document.querySelectorAll('.avatar-option').forEach(function(opt) {
        opt.classList.remove('selected');
    });
    el.classList.add('selected');
    document.getElementById('avatar-input').value = avatarId;
}
