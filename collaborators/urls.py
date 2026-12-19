from rest_framework.routers import DefaultRouter

from collaborators.views import CollaboratorViewSet

router = DefaultRouter()
router.register("collaborators", CollaboratorViewSet, basename="collaborator")

urlpatterns = router.urls
