import graphene
import vocational_test.schema

schema = graphene.Schema(
    query=vocational_test.schema.Query,
    mutation=vocational_test.schema.Mutation,
)