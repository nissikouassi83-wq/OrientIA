"""
Migration 0008 : ajout des index HNSW (pgvector) sur les colonnes d'embedding.

Index HNSW (Hierarchical Navigable Small World) :
    - m=16          : connexions par nœud (compromis vitesse / précision)
    - ef_construction=64 : taille liste candidats à la construction

Ces paramètres offrent un recall >95 % et des recherches sub-seconde sur des millions
de vecteurs (cf. §5.2.2 du mémoire).

La migration est conditionnelle : elle ne s'exécute que si USE_PGVECTOR=true.
En mode SQLite (développement), elle est silencieusement ignorée.
"""
from __future__ import annotations

from django.conf import settings
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0007_alter_job_embedding'),
    ]

    operations = []

    def apply(self, project_state, schema_editor, collect_sql=False):
        use_pgvector = getattr(settings, 'USE_PGVECTOR', False)

        if use_pgvector:
            with schema_editor.connection.cursor() as cursor:
                # Index HNSW sur les embeddings de profil (Profile.profile_embedding)
                cursor.execute("""
                    CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_profile_embedding_hnsw
                    ON core_profile
                    USING hnsw (profile_embedding vector_cosine_ops)
                    WITH (m = 16, ef_construction = 64);
                """)

                # Index HNSW sur les embeddings de métier (Job.embedding)
                cursor.execute("""
                    CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_job_embedding_hnsw
                    ON core_job
                    USING hnsw (embedding vector_cosine_ops)
                    WITH (m = 16, ef_construction = 64);
                """)

                # Index HNSW sur les embeddings de compétence (Skill.embedding)
                cursor.execute("""
                    CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_skill_embedding_hnsw
                    ON core_skill
                    USING hnsw (embedding vector_cosine_ops)
                    WITH (m = 16, ef_construction = 64);
                """)

        return super().apply(project_state, schema_editor, collect_sql)

    def unapply(self, project_state, schema_editor):
        use_pgvector = getattr(settings, 'USE_PGVECTOR', False)

        if use_pgvector:
            with schema_editor.connection.cursor() as cursor:
                cursor.execute('DROP INDEX IF EXISTS idx_profile_embedding_hnsw;')
                cursor.execute('DROP INDEX IF EXISTS idx_job_embedding_hnsw;')
                cursor.execute('DROP INDEX IF EXISTS idx_skill_embedding_hnsw;')

        return super().unapply(project_state, schema_editor)
