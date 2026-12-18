def home_url_name(user):
    """Return the named home page appropriate for the user's role."""
    return "manage_books" if user.role == "admin" else "catalogue"
