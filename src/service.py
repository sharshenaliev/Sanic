from sqlalchemy import select, insert, update, delete
from sqlalchemy.orm import selectinload, joinedload
from src.models import User, Account, Transaction


async def get_user(session, **kwargs):
    stmt = select(User).filter_by(**kwargs)
    result = await session.execute(stmt)
    user = result.scalar()
    return user


async def create_user(session, **kwargs):
    async with session.begin():
        stmt = insert(User).values(**kwargs).returning(User)
        result = await session.execute(stmt)
        user = result.scalar()
        return user


async def update_user(session, pk, **kwargs):
    async with session.begin():
        stmt = update(User).values(**kwargs).filter_by(id=pk).returning(User)
        result = await session.execute(stmt)
        return result.scalar()


async def delete_user(session, pk):
    async with session.begin():
        stmt = delete(User).where(User.id == pk)
        result = await session.execute(stmt)
        return True


async def get_users(session):
    stmt = select(User).options(selectinload(User.accounts))
    result = await session.execute(stmt)
    users = result.scalars().all()
    return users


async def get_accounts(session, **kwargs):
    stmt = select(Account).filter_by(**kwargs)
    result = await session.execute(stmt)
    accounts = result.scalars().all()
    return accounts


async def get_transactions(session, **kwargs):
    stmt = select(Transaction).filter_by(**kwargs).options(
        joinedload(Transaction.account),
        joinedload(Transaction.user)
    )
    result = await session.execute(stmt)
    transactions = result.scalars().all()
    return transactions


async def get_or_create_account(session, account_id, user_id):
    stmt = select(Account).filter_by(name=account_id, user_id=user_id)
    result = await session.execute(stmt)
    account = result.scalar()
    if not account:
        account = Account(
            user_id=user_id, balance=0, name=account_id,
        )
        session.add(account)
        await session.flush()
    return account


async def get_or_create_transaction(session, **kwargs):
    stmt = select(Transaction).filter_by(transaction_id=kwargs.get("transaction_id"))
    result = await session.execute(stmt)
    transaction = result.scalar()
    if transaction:
        return False
    transaction = Transaction(**kwargs)
    session.add(transaction)
    await session.flush()
    return transaction
