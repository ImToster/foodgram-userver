#include "auth/jwt.hpp"

#include <chrono>
#include <exception>
#include <stdexcept>

#include <userver/components/component_config.hpp>
#include <userver/crypto/jwt.hpp>
#include <userver/formats/json/inline.hpp>
#include <userver/utils/datetime_light.hpp>
#include <userver/yaml_config/merge_schemas.hpp>

namespace foodgram::auth {

namespace {

constexpr std::chrono::hours kTokenLifetime{24 * 7};

}  // namespace

Jwt::Jwt(const userver::components::ComponentConfig& config, const userver::components::ComponentContext& context)
    : ComponentBase(config, context),
      secret_(config["secret"].As<std::string>()),
      signer_(secret_),
      verifier_(secret_) {
    if (secret_.size() < 32) {
        throw std::runtime_error("jwt.secret must contain at least 32 bytes for HS256");
    }
}

std::string Jwt::MakeToken(std::int64_t user_id) const {
    const auto expires_at = userver::utils::datetime::Timestamp(
        userver::utils::datetime::Now() + kTokenLifetime
    );
    const auto payload = userver::formats::json::MakeObject(
        "user_id",
        user_id,
        "exp",
        static_cast<std::int64_t>(expires_at)
    );
    return userver::crypto::jwt::MakeToken(payload, signer_);
}

std::optional<std::int64_t> Jwt::VerifyUserId(std::string_view token) const {
    try {
        const auto verified = userver::crypto::jwt::Verify(
            token,
            verifier_,
            {.expiration = userver::crypto::jwt::ExpirationPolicy::kRequired}
        );
        const auto user_id = verified.payload["user_id"];
        if (!user_id.IsInt64()) {
            return std::nullopt;
        }
        return user_id.As<std::int64_t>();
    } catch (const std::exception&) {
        return std::nullopt;
    }
}

userver::yaml_config::Schema Jwt::GetStaticConfigSchema() {
    return userver::yaml_config::MergeSchemas<userver::components::ComponentBase>(R"(
type: object
description: Issues and verifies user tokens with HS256
additionalProperties: false
required: [secret]
properties:
    secret:
        type: string
        description: Shared HS256 secret of at least 32 bytes
)");
}

}  // namespace foodgram::auth
