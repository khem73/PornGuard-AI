# Third-party notices for PornGuard AI

## Public model-free package

The public build contains the project-maintained curated domain list and a
pinned Public Suffix List snapshot. It does not contain aggregated third-party
adult-domain feeds, model weights, or inference runtime files. AI image and
video detection are unavailable in this build.

## Public Suffix List

- Source: https://github.com/publicsuffix/list
- Pinned commit: d55ac0cfb7319178f9a0fa26a12a5d259a553226
- Snapshot SHA-256: 8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2
- Licence: Mozilla Public License 2.0 (MPL-2.0)
- Notice: `third_party_licenses/public_suffix_list-LICENSE.txt`

The compiled data is in `psl_data.js`. The MPL-2.0 notice is retained in the
public package.

## Project-maintained domain list

The packaged curated list is maintained in this repository and is licensed
with the project under AGPL-3.0. No third-party aggregate domain feed is
included in any build profile.

## Model-backed development

NudeNet weights and ONNX Runtime assets are not part of the public package.
The model-backed route remains blocked pending separate rights verification
and approval. A private or development build is not permission to redistribute
those assets.

## Project licence

PornGuard AI source code is licensed under the GNU AGPL-3.0. See `LICENSE`.
