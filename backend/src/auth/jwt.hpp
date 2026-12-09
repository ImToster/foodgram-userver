#pragma once

#include <cstdint>
#include <optional>
#include <string>
#include <string_view>

#include <userver/components/component_base.hpp>
#include <userver/crypto/signers.hpp>
#include <userver/crypto/verifiers.hpp>
#include <userver/yaml_config/schema.hpp>

namespace foodgram::auth {

class Jwt final : public userver::components::ComponentBase {
public:
    static constexpr std::string_view kName = "jwt";

    Jwt(const userver::components::ComponentConfig& config, const userver::components::ComponentContext& context);

    std::string MakeToken(std::int64_t user_id) const;

    std::optional<std::int64_t> VerifyUserId(std::string_view token) const;

    static userver::yaml_config::Schema GetStaticConfigSchema();

private:
    const std::string secret_;
    const userver::crypto::SignerHs256 signer_;
    const userver::crypto::VerifierHs256 verifier_;
};

}  // namespace foodgram::auth
