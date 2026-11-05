"""Real format/runtime integration with synthetic embeddings and generation."""
import zipfile
import pytest
from kpack_builder.core import PackError
from product.packrag.developer_pack import build
from product.packrag.validation import validate_product
from product.packrag.packs import VerifiedPack, SessionRegistry
from product.packrag.runtime import PackRAG
from product.packrag.retrieval import Query
from product.packrag.generation_policy import QUOTES
from product.packrag.generator_api import Generated
from product.tests.test_runtime_contracts import UnitEncoder, UnitTokenizer
from scripts.developer_import import prepare


@pytest.fixture
def fixture(tmp_path):
    built = build(tmp_path/'built', [dict(id='repair', title='Cobalt-Q', locator='inspection',
        text='Disconnect Cobalt-Q power before inspection.', aliases=['Cobalt-Q'])], UnitEncoder())
    output = tmp_path/'unsigned.kpack'
    report = prepare(built['path'], output)
    return built, output, report


def test_unsigned_requires_explicit_policy_and_retains_signature_checks(fixture):
    built, path, report = fixture
    assert report['publisher_authenticated'] is False
    assert 'manifest.sig' not in zipfile.ZipFile(path).namelist()
    with pytest.raises(PackError): validate_product(path, [], developer_mode=True)
    with pytest.raises(PackError): validate_product(path, [], allow_unsigned_development=True)
    # Wrong/unknown signatures are not silently downgraded even in the permissive mode.
    with pytest.raises(PackError):
        validate_product(built['path'], [bytes(32)], developer_mode=True, allow_unsigned_development=True)
    signed = validate_product(built['path'], [built['public_key']], developer_mode=True, allow_unsigned_development=True)
    assert signed['publisher_authenticated'] is True


@pytest.mark.parametrize('attack', ['corrupt', 'traversal', 'profile', 'signature'])
def test_unsigned_does_not_bypass_integrity_or_format(fixture, tmp_path, attack):
    import json
    from kpack_builder.core import canonical
    _, source, _ = fixture
    path = tmp_path/f'{attack}.kpack'
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(path, 'w') as dst:
        for entry in src.infolist():
            data = src.read(entry.filename)
            if attack == 'corrupt' and entry.filename == 'dense.kdx': data = data[:-1] + bytes([data[-1] ^ 1])
            if attack == 'profile' and entry.filename == 'manifest.json':
                manifest=json.loads(data);manifest['embedding_profile']['dimension']=999;data=canonical(manifest)
            dst.writestr(entry.filename, data)
        if attack == 'traversal': dst.writestr('../escape.txt', 'no')
        if attack == 'signature': dst.writestr('manifest.sig', bytes(64))
    with pytest.raises(PackError):
        validate_product(path, [], developer_mode=True, allow_unsigned_development=True)


def test_prepare_version_and_no_overwrite(fixture, tmp_path):
    built, path, _ = fixture
    with pytest.raises(FileExistsError): prepare(built['path'], path)
    updated=prepare(built['path'], tmp_path/'next.kpack', version='2.0.0')
    assert updated['version']=='2.0.0'


def test_unsigned_pack_reaches_integrated_answer_pipeline(fixture):
    class Generator(UnitTokenizer):
        metadata={'synthetic': True}
        generation_policy=QUOTES
        def generate(self, prompt):
            assert prompt.evidence[0].chunk['canonical_text']=='Disconnect Cobalt-Q power before inspection.'
            return Generated('</think>1. Disconnect Cobalt-Q power before inspection. [S1]', False, (), {'synthetic':True})
    _, path, _ = fixture
    with VerifiedPack(path, [], developer_mode=True, allow_unsigned_development=True) as pack:
        assert pack.audit['trust_basis']=='DEVELOPMENT_UNSIGNED'
        registry=SessionRegistry();registry.activate(pack)
        answer=PackRAG(registry, UnitEncoder(), Generator(), QUOTES).answer(Query('How do I inspect Cobalt-Q?', '2026-10-27'))
        assert answer['state']=='ANSWER_ACCEPTED'
        assert answer['sources']
